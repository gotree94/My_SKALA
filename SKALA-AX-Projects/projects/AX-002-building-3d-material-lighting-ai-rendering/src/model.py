"""3D 씬·재질·조명·분위기 데이터 모델 및 검증."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any


@dataclass
class SiteSpec:
    name: str
    width: float
    height: float

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class Material:
    id: str
    name: str
    color: tuple[int, int, int]
    roughness: float
    metallic: float
    opacity: float
    category: str = "wall"

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        d["color"] = list(self.color)
        return d


@dataclass
class Lighting:
    id: str
    name: str
    sun_azimuth: float
    sun_elevation: float
    sun_color: tuple[int, int, int]
    ambient: float
    interior_glow: float
    sky_color: tuple[int, int, int]

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        d["sun_color"] = list(self.sun_color)
        d["sky_color"] = list(self.sky_color)
        return d


@dataclass
class Mass:
    id: str
    name: str
    x: float
    y: float
    w: float
    d: float
    h: float
    material_id: str
    window_ratio: float = 0.35

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class Mood:
    id: str
    name: str
    keywords: list[str]
    preferred_materials: list[str]
    preferred_lighting: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class RenderResult:
    mood_id: str
    mood_name: str
    lighting: Lighting
    mass_materials: dict[str, str]
    rationale_ko: str
    image_path: str
    score: float
    metrics: dict[str, float] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "mood_id": self.mood_id,
            "mood_name": self.mood_name,
            "lighting": self.lighting.to_dict(),
            "mass_materials": self.mass_materials,
            "rationale_ko": self.rationale_ko,
            "image_path": self.image_path,
            "score": self.score,
            "metrics": self.metrics,
        }


@dataclass
class SceneInput:
    site: SiteSpec
    materials: list[Material]
    lighting: list[Lighting]
    masses: list[Mass]
    moods: list[Mood]

    def material_map(self) -> dict[str, Material]:
        return {m.id: m for m in self.materials}

    def lighting_map(self) -> dict[str, Lighting]:
        return {l.id: l for l in self.lighting}

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "SceneInput":
        s = data["site"]
        site = SiteSpec(str(s["name"]), float(s["width"]), float(s["height"]))
        materials = [
            Material(
                id=str(m["id"]), name=str(m["name"]),
                color=tuple(int(c) for c in m["color"]),
                roughness=float(m["roughness"]), metallic=float(m["metallic"]),
                opacity=float(m["opacity"]), category=str(m.get("category", "wall")),
            )
            for m in data["materials"]
        ]
        lighting = [
            Lighting(
                id=str(l["id"]), name=str(l["name"]),
                sun_azimuth=float(l["sun_azimuth"]),
                sun_elevation=float(l["sun_elevation"]),
                sun_color=tuple(int(c) for c in l["sun_color"]),
                ambient=float(l["ambient"]), interior_glow=float(l["interior_glow"]),
                sky_color=tuple(int(c) for c in l["sky_color"]),
            )
            for l in data["lighting"]
        ]
        masses = [
            Mass(
                id=str(b["id"]), name=str(b["name"]),
                x=float(b["x"]), y=float(b["y"]), w=float(b["w"]),
                d=float(b["d"]), h=float(b["h"]),
                material_id=str(b["material_id"]),
                window_ratio=float(b.get("window_ratio", 0.35)),
            )
            for b in data["masses"]
        ]
        moods = [
            Mood(
                id=str(m["id"]), name=str(m["name"]),
                keywords=[str(k) for k in m["keywords"]],
                preferred_materials=[str(p) for p in m["preferred_materials"]],
                preferred_lighting=str(m["preferred_lighting"]),
            )
            for m in data["moods"]
        ]
        obj = cls(site, materials, lighting, masses, moods)
        obj.validate()
        return obj

    @classmethod
    def from_json(cls, path: str | Path) -> "SceneInput":
        with open(path, "r", encoding="utf-8") as f:
            return cls.from_dict(json.load(f))

    def validate(self) -> None:
        if self.site.width <= 0 or self.site.height <= 0:
            raise ValueError("대지 크기는 0보다 커야 합니다.")
        if not self.materials or not self.lighting or not self.masses or not self.moods:
            raise ValueError("재질/조명/매스/분위기 목록이 비어 있을 수 없습니다.")
        mat_ids = {m.id for m in self.materials}
        light_ids = {l.id for l in self.lighting}
        for b in self.masses:
            if b.w <= 0 or b.d <= 0 or b.h <= 0:
                raise ValueError(f"매스 {b.id}의 크기가 올바르지 않습니다.")
            if b.x < 0 or b.y < 0 or b.x + b.w > self.site.width + 1e-6 or b.y + b.d > self.site.height + 1e-6:
                raise ValueError(f"매스 {b.id}이(가) 대지 범위를 벗어납니다.")
            if b.material_id not in mat_ids:
                raise ValueError(f"매스 {b.id}의 재질 {b.material_id}이(가) 정의되지 않았습니다.")
            if not 0 <= b.window_ratio <= 1:
                raise ValueError(f"매스 {b.id}의 창 비율은 0~1이어야 합니다.")
        for m in self.materials:
            if any(c < 0 or c > 255 for c in m.color):
                raise ValueError(f"재질 {m.id}의 색상은 0~255이어야 합니다.")
            if not 0 <= m.opacity <= 1 or not 0 <= m.roughness <= 1 or not 0 <= m.metallic <= 1:
                raise ValueError(f"재질 {m.id}의 속성은 0~1이어야 합니다.")
        for mood in self.moods:
            if mood.preferred_lighting not in light_ids:
                raise ValueError(f"분위기 {mood.id}의 조명 {mood.preferred_lighting}이(가) 정의되지 않았습니다.")
            for mid in mood.preferred_materials:
                if mid not in mat_ids:
                    raise ValueError(f"분위기 {mood.id}의 재질 {mid}이(가) 정의되지 않았습니다.")

    def to_dict(self) -> dict[str, Any]:
        return {
            "site": self.site.to_dict(),
            "materials": [m.to_dict() for m in self.materials],
            "lighting": [l.to_dict() for l in self.lighting],
            "masses": [b.to_dict() for b in self.masses],
            "moods": [m.to_dict() for m in self.moods],
        }
