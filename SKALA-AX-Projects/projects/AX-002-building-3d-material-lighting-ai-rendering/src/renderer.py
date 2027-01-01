"""아이소메트릭 3D 소프트웨어 렌더러 (Pillow, 외부 엔진 불필요)."""

from __future__ import annotations

import math
from typing import Iterable

from PIL import Image, ImageDraw

from .model import Lighting, Material, Mass, SceneInput

COS30 = math.cos(math.radians(30))
SIN30 = math.sin(math.radians(30))
GLASS_COLOR = (96, 148, 184)
WARM_GLOW = (255, 214, 140)


def _clamp(v: float) -> int:
    return max(0, min(255, int(round(v))))


def _sun_vector(light: Lighting) -> tuple[float, float, float]:
    el = math.radians(light.sun_elevation)
    az = math.radians(light.sun_azimuth)
    return (math.cos(el) * math.sin(az), math.cos(el) * math.cos(az), math.sin(el))


def _project(x: float, y: float, z: float, ox: float, oy: float,
             scale: float) -> tuple[float, float]:
    return (ox + (x - y) * COS30 * scale, oy + (x + y) * SIN30 * scale - z * scale)


def _shade(color: tuple[int, int, int], normal: tuple[float, float, float],
           light: Lighting, sun: tuple[float, float, float],
           mat: Material | None) -> tuple[int, int, int]:
    ndotl = max(0.0, sum(a * b for a, b in zip(normal, sun)))
    elev_factor = 0.45 + 0.55 * (light.sun_elevation / 90.0)
    intensity = light.ambient + ndotl * elev_factor * (1.0 - light.ambient)
    sun_rgb = light.sun_color
    out = []
    for c, sc in zip(color, sun_rgb):
        lit = c * intensity * (0.55 + 0.45 * sc / 255.0)
        if mat is not None:
            spec = (1.0 - mat.roughness) * (0.35 + mat.metallic * 0.65) * ndotl
            lit += spec * 90.0
        out.append(_clamp(lit))
    return tuple(out)


def _convex_hull(points: list[tuple[float, float]]) -> list[tuple[float, float]]:
    pts = sorted(set(points))
    if len(pts) <= 2:
        return pts

    def cross(o: tuple[float, float], a: tuple[float, float], b: tuple[float, float]) -> float:
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower: list[tuple[float, float]] = []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    upper: list[tuple[float, float]] = []
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def _shadow_polygon(mass: Mass, sun: tuple[float, float, float],
                    ox: float, oy: float, scale: float) -> list[tuple[float, float]]:
    sx, sy, sz = sun
    if sz <= 0.05:
        sz = 0.05
    dx = -mass.h * sx / sz
    dy = -mass.h * sy / sz
    base = [
        (mass.x, mass.y), (mass.x + mass.w, mass.y),
        (mass.x + mass.w, mass.y + mass.d), (mass.x, mass.y + mass.d),
    ]
    shifted = [(x + dx, y + dy) for x, y in base]
    hull = _convex_hull([(x, y) for x, y in base + shifted])
    return [_project(x, y, 0.0, ox, oy, scale) for x, y in hull]


def _window_quads(mass: Mass, side: str, ox: float, oy: float,
                  scale: float) -> list[list[tuple[float, float]]]:
    floors = max(1, int(round(mass.h / 3.0)))
    ratio = mass.window_ratio
    if ratio <= 0:
        return []
    quads: list[list[tuple[float, float]]] = []
    cols = 3
    band = ratio * 0.72
    for f in range(floors):
        z0 = f * 3.0 + 0.9
        z1 = min(mass.h, z0 + 0.9 + 1.4 * band)
        for c in range(cols):
            u0 = (c + 0.18) / cols
            u1 = (c + 0.82) / cols
            if side == "east":
                x = mass.x + mass.w
                y0, y1 = mass.y + mass.d * u0, mass.y + mass.d * u1
                pts = [(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)]
            else:
                y = mass.y + mass.d
                x0, x1 = mass.x + mass.w * u0, mass.x + mass.w * u1
                pts = [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]
            quads.append([_project(*p, ox, oy, scale) for p in pts])
    return quads


def _face_definitions(mass: Mass) -> list[tuple[str, tuple[float, float, float], list[tuple[float, float, float]]]]:
    x, y, w, d, h = mass.x, mass.y, mass.w, mass.d, mass.h
    return [
        ("top", (0.0, 0.0, 1.0),
         [(x, y, h), (x + w, y, h), (x + w, y + d, h), (x, y + d, h)]),
        ("east", (1.0, 0.0, 0.0),
         [(x + w, y, 0), (x + w, y + d, 0), (x + w, y + d, h), (x + w, y, h)]),
        ("north", (0.0, 1.0, 0.0),
         [(x, y + d, 0), (x + w, y + d, 0), (x + w, y + d, h), (x, y + d, h)]),
    ]


def render_scene(scene: SceneInput, lighting: Lighting,
                 mass_materials: dict[str, str], out_path: str,
                 width: int = 900, height: int = 640) -> str:
    """현재 재질/조명 조합을 PNG로 렌더링하고 경로를 반환한다."""
    sun = _sun_vector(lighting)
    corners: list[tuple[float, float, float]] = [
        (x, y, z)
        for x in (0.0, scene.site.width)
        for y in (0.0, scene.site.height)
        for z in (0.0, max((m.h for m in scene.masses), default=15.0))
    ]
    xs = [_project(*c, 0, 0, 1.0)[0] for c in corners]
    ys = [_project(*c, 0, 0, 1.0)[1] for c in corners]
    span_x = max(xs) - min(xs)
    span_y = max(ys) - min(ys)
    pad = 46.0
    scale = min((width - 2 * pad) / span_x, (height - 2 * pad) / span_y)
    ox = (width - span_x * scale) / 2 - min(xs) * scale
    oy = (height - span_y * scale) / 2 - min(ys) * scale

    sky = lighting.sky_color
    img = Image.new("RGB", (width, height), sky)
    draw = ImageDraw.Draw(img, "RGBA")
    for row in range(height):
        t = row / max(1, height - 1)
        col = tuple(_clamp(c * (1.0 - 0.18 * t) + 235 * 0.18 * t) for c in sky)
        draw.line([(0, row), (width, row)], fill=col + (255,))

    site_poly = [
        _project(x, y, 0.0, ox, oy, scale)
        for x, y in [(0, 0), (scene.site.width, 0),
                     (scene.site.width, scene.site.height), (0, scene.site.height)]
    ]
    ground = _shade((176, 184, 166), (0.0, 0.0, 1.0), lighting, sun, None)
    draw.polygon(site_poly, fill=ground + (255,), outline=(90, 96, 86, 255))

    shadow_layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow_layer)
    shadow_alpha = int(60 + (1.0 - lighting.ambient) * 85)
    for mass in scene.masses:
        poly = _shadow_polygon(mass, sun, ox, oy, scale)
        if len(poly) >= 3:
            sd.polygon(poly, fill=(30, 38, 52, shadow_alpha))
    img = Image.alpha_composite(img.convert("RGBA"), shadow_layer).convert("RGB")
    draw = ImageDraw.Draw(img, "RGBA")

    mat_map = scene.material_map()
    ordered = sorted(scene.masses, key=lambda m: m.x + m.w / 2 + m.y + m.d / 2)
    for mass in ordered:
        mat = mat_map[mass_materials[mass.id]]
        for side, normal, verts in _face_definitions(mass):
            poly = [_project(*v, ox, oy, scale) for v in verts]
            face_color = _shade(mat.color, normal, lighting, sun, mat)
            draw.polygon(poly, fill=face_color + (int(round(255 * mat.opacity)),),
                         outline=(45, 50, 56, 200))
            if side in ("east", "north") and mass.window_ratio > 0:
                night_mix = max(0.0, 1.0 - lighting.ambient * 2.0) * lighting.interior_glow
                win_color = tuple(
                    _clamp(GLASS_COLOR[i] * (1 - night_mix) + WARM_GLOW[i] * night_mix)
                    for i in range(3)
                )
                win_color = _shade(win_color, normal, lighting, sun, None)
                for q in _window_quads(mass, side, ox, oy, scale):
                    draw.polygon(q, fill=win_color + (225,))

    from pathlib import Path
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path, format="PNG")
    return out_path
