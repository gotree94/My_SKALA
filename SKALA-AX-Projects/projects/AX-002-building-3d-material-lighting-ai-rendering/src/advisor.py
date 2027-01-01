"""분위기 키워드 기반 재질·조명 AI 추천기 (오프라인 규칙 + LLM 연동 슬롯)."""

from __future__ import annotations

import os

from .model import Lighting, Material, Mood, SceneInput

CATEGORY_AFFINITY = {
    "wall": 1.0,
    "glass": 0.9,
    "roof": 0.8,
    "accent": 0.6,
}

KEYWORD_HINTS = {
    "따뜻": ("warm", "우드·테라코타 등 온성 재질과 낮은 태양 고도를 선호합니다."),
    "차가": ("cool", "유리·금속 등 냉성 재질과 높은 환경광을 선호합니다."),
    "야경": ("night", "실내 발광을 강조하고 환경광을 낮춰 대비를 확보합니다."),
    "주간": ("day", "자연광 중심의 균일한 조명으로 재질 색을 정확히 드러냅니다."),
    "절제": ("minimal", "저채도 재질과 단일 계열 팔레트로 절제감을 줍니다."),
    "고급": ("premium", "금속성·유리 비중을 높여 입면의 반사 대비를 강조합니다."),
    "자연": ("nature", "목재·석재 계열로 주변 경관과의 어울림을 높입니다."),
    "도시": ("urban", "콘크리트·유리 조합으로 도시적 입면을 구성합니다."),
}


def _keyword_signals(mood: Mood) -> tuple[list[str], list[str]]:
    tags: list[str] = []
    notes: list[str] = []
    text = " ".join([mood.name, *mood.keywords])
    for kw, (tag, note) in KEYWORD_HINTS.items():
        if kw in text:
            tags.append(tag)
            notes.append(note)
    return tags, notes


def _score_material(mat: Material, mood: Mood, tags: list[str]) -> float:
    score = 0.0
    if mat.id in mood.preferred_materials:
        score += 40.0
    r, g, b = mat.color
    warmth = (r - b) / 255.0
    if "warm" in tags:
        score += warmth * 25.0
    if "cool" in tags:
        score += -warmth * 25.0
    if "minimal" in tags:
        chroma = max(mat.color) - min(mat.color)
        score += (1.0 - chroma / 255.0) * 20.0
    if "premium" in tags:
        score += mat.metallic * 22.0 + (1.0 - mat.roughness) * 12.0
    if "nature" in tags and mat.category in ("wall", "accent"):
        score += CATEGORY_AFFINITY[mat.category] * 10.0
    if "urban" in tags and mat.category in ("wall", "glass"):
        score += CATEGORY_AFFINITY[mat.category] * 10.0
    return round(score, 3)


def _score_lighting(light: Lighting, mood: Mood, tags: list[str]) -> float:
    score = 0.0
    if light.id == mood.preferred_lighting:
        score += 50.0
    if "night" in tags:
        score += light.interior_glow * 40.0 - light.ambient * 20.0
    if "day" in tags:
        score += light.ambient * 20.0 + (light.sun_elevation / 90.0) * 15.0
    if "warm" in tags:
        score += (light.sun_color[0] - light.sun_color[2]) / 255.0 * 25.0
    if "cool" in tags:
        score += (light.sun_color[2] - light.sun_color[0]) / 255.0 * 25.0
    if "premium" in tags or "minimal" in tags:
        score += (1.0 - light.ambient) * 12.0
    return round(score, 3)


def recommend(scene: SceneInput, mood: Mood) -> tuple[dict[str, str], Lighting, str, float]:
    """분위기에 맞는 매스별 재질 매핑과 조명을 추천한다."""
    tags, notes = _keyword_signals(mood)
    materials = scene.materials
    mat_scores = {m.id: _score_material(m, mood, tags) for m in materials}
    ranked_mats = sorted(materials, key=lambda m: mat_scores[m.id], reverse=True)
    preferred = [mid for mid in mood.preferred_materials if mid in mat_scores]
    pool = preferred if preferred else [m.id for m in ranked_mats[:2]]
    if not pool:
        pool = [ranked_mats[0].id]

    mass_materials: dict[str, str] = {}
    for idx, mass in enumerate(scene.masses):
        mass_materials[mass.id] = pool[idx % len(pool)]

    lights = scene.lighting
    ranked_lights = sorted(lights, key=lambda l: _score_lighting(l, mood, tags), reverse=True)
    chosen_light = ranked_lights[0]
    avg_mat = sum(mat_scores[mid] for mid in mass_materials.values()) / max(1, len(mass_materials))
    light_score = _score_lighting(chosen_light, mood, tags)
    confidence = round(min(100.0, max(0.0, 50 + avg_mat * 0.5 + light_score * 0.4)), 1)

    mat_names = sorted({scene.material_map()[mid].name for mid in mass_materials.values()})
    rationale = " ".join([
        f"'{mood.name}' 분위기 키워드({', '.join(mood.keywords)})를 기준으로 "
        f"재질 {', '.join(mat_names)}와 조명 '{chosen_light.name}'을 추천했습니다.",
        *notes,
    ])
    if os.environ.get("SKALA_LLM_ENDPOINT"):
        rationale += " [LLM 연동 슬롯 활성화 / 오프라인 추천 결과]"
    return mass_materials, chosen_light, rationale, confidence
