"""제약 기반 배치안 생성기 (전략별 후보 탐색 + 시드 기반 재현)."""

from __future__ import annotations

import math
import os
import random

from .metrics import evaluate
from .model import (
    BuildingPlacement,
    LayoutCandidate,
    ParkingBlock,
    ProjectInput,
)

STRATEGIES = [
    ("south_aligned", "남향·일조 우선 배치"),
    ("courtyard", "중앙 마당형 배치"),
    ("perimeter", "외곽 라인 배치"),
]

GRID_STEP = 2.0
PARKING_CLEARANCE = 1.0


def _overlap(ax: float, ay: float, aw: float, ad: float,
             bx: float, by: float, bw: float, bd: float, gap: float = 0.0) -> bool:
    return (
        ax < bx + bw + gap and bx < ax + aw + gap
        and ay < by + bd + gap and by < ay + ad + gap
    )


def _building_candidates(project: ProjectInput, w: float, d: float) -> list[tuple[float, float, int]]:
    x0, y0, x1, y1 = project.site.buildable_rect
    out: list[tuple[float, float, int]] = []
    for rot, (bw, bd) in ((0, (w, d)), (90, (d, w))):
        if bw > x1 - x0 + 1e-6 or bd > y1 - y0 + 1e-6:
            continue
        x = x0
        while x + bw <= x1 + 1e-6:
            y = y0
            while y + bd <= y1 + 1e-6:
                out.append((round(x, 3), round(y, 3), rot))
                y += GRID_STEP
            x += GRID_STEP
    return out


def _parking_sizes(project: ProjectInput) -> list[tuple[float, float]]:
    need_area = project.parking.required_spaces * project.parking.space_area
    sd = project.parking.stall_d
    sizes: list[tuple[float, float]] = []
    w = 12.0
    while w <= project.site.width:
        d = math.ceil((need_area / w) / sd) * sd
        if d <= project.site.height:
            sizes.append((round(w, 3), round(d, 3)))
        w += 2.0
    if not sizes:
        side = math.ceil(math.sqrt(need_area))
        sizes.append((float(side), float(side)))
    return sizes


def _place_parking(project: ProjectInput, placements: list[BuildingPlacement],
                   rng: random.Random) -> ParkingBlock | None:
    if project.parking.required_spaces <= 0:
        return None
    site = project.site
    ent = site.entrance
    ex, ey = float(ent["x"]), float(ent["y"])
    options: list[tuple[float, ParkingBlock]] = []
    for w, d in _parking_sizes(project):
        step = GRID_STEP
        x = 0.0
        while x + w <= site.width + 1e-6:
            y = 0.0
            while y + d <= site.height + 1e-6:
                clash = any(
                    _overlap(x, y, w, d, p.x, p.y, p.w, p.d, PARKING_CLEARANCE)
                    for p in placements
                )
                if not clash:
                    cx, cy = x + w / 2, y + d / 2
                    dist = math.hypot(cx - ex, cy - ey)
                    compact = abs(w / d - 1.6)
                    cost = dist + compact * 4.0 + rng.uniform(0, 0.5)
                    options.append((cost, ParkingBlock(
                        x=round(x, 3), y=round(y, 3), w=w, d=d,
                        spaces=int(w * d // project.parking.space_area),
                    )))
                y += step
            x += step
    if not options:
        return None
    options.sort(key=lambda item: item[0])
    return options[0][1]


def _strategy_score(strategy: str, cand: tuple[float, float, int],
                    project: ProjectInput) -> float:
    x, y, rot = cand
    x0, y0, x1, y1 = project.site.buildable_rect
    cx = (x0 + x1) / 2
    cy = (y0 + y1) / 2
    if strategy == "south_aligned":
        return -y * 2.0 - rot * 3.0
    if strategy == "courtyard":
        return math.hypot(x - cx, y - cy) * 1.5
    dist_to_edge = min(x - x0, x1 - x - 12, y - y0, y1 - y - 12)
    return dist_to_edge


def _signature(candidate: LayoutCandidate) -> tuple:
    return tuple(
        (p.building_id, round(p.x, 1), round(p.y, 1), p.rotation)
        for p in sorted(candidate.placements, key=lambda p: p.building_id)
    )


def _build_layout(project: ProjectInput, strategy: str, rng: random.Random) -> LayoutCandidate | None:
    x0, y0, x1, y1 = project.site.buildable_rect
    gap = project.constraints.min_building_gap
    order = sorted(project.buildings, key=lambda b: b.footprint_w * b.footprint_d, reverse=True)
    if rng.random() < 0.35:
        rng.shuffle(order)

    placements: list[BuildingPlacement] = []
    for b in order:
        options = _building_candidates(project, b.footprint_w, b.footprint_d)
        if not options:
            return None
        valid = []
        for x, y, rot in options:
            w, d = (b.footprint_w, b.footprint_d) if rot == 0 else (b.footprint_d, b.footprint_w)
            if any(_overlap(x, y, w, d, p.x, p.y, p.w, p.d, gap) for p in placements):
                continue
            score = _strategy_score(strategy, (x, y, rot), project) + rng.uniform(0, 3.0)
            valid.append((score, BuildingPlacement(
                building_id=b.id, name=b.name, x=x, y=y, w=w, d=d,
                floors=b.floors, rotation=rot,
            )))
        if not valid:
            return None
        valid.sort(key=lambda item: item[0])
        pick = valid[0][1] if rng.random() < 0.8 else valid[rng.randrange(min(4, len(valid)))][1]
        placements.append(pick)

    parking = _place_parking(project, placements, rng)
    parking_blocks = [parking] if parking else []
    metrics = evaluate(placements, parking_blocks, project)
    return LayoutCandidate(
        id="", strategy=strategy, title_ko="", description_ko="",
        placements=placements, parking_blocks=parking_blocks, metrics=metrics,
    )


def describe_candidate_ko(candidate: LayoutCandidate, project: ProjectInput) -> str:
    m = candidate.metrics
    title = next((t for s, t in STRATEGIES if s == candidate.strategy), candidate.strategy)
    lines = [
        f"{title} 기반 후보로, 건물 {len(candidate.placements)}개와 "
        f"주차 {m.parking_provided}면을 배치했습니다.",
        f"건폐율 {m.coverage * 100:.1f}%(허용 {project.site.max_coverage * 100:.1f}%), "
        f"용적률 {m.far:.2f}(허용 {project.site.max_far:.2f}), "
        f"최소 건물 간격 {m.actual_min_gap:.1f}m입니다.",
    ]
    if m.constraints_satisfied:
        lines.append("모든 입력 제약을 충족하는 실행 가능한 배치안입니다.")
    else:
        lines.append("일부 제약이 미충족되어 조정이 필요합니다: " + "; ".join(m.violations))
    env = os.environ.get("SKALA_LLM_ENDPOINT")
    if env:
        lines.append(f"[LLM 연동 슬롯: {env} / 오프라인 설명 생성 모드]")
    return " ".join(lines)


def generate_candidates(
    project: ProjectInput,
    n_candidates: int = 3,
    seed: int = 42,
    restarts: int = 80,
) -> list[LayoutCandidate]:
    results: list[LayoutCandidate] = []
    seen: set[tuple] = set()
    for strategy, _ in STRATEGIES:
        best: LayoutCandidate | None = None
        for i in range(restarts):
            rng = random.Random(seed * 1009 + i * 37 + len(strategy) * 17)
            cand = _build_layout(project, strategy, rng)
            if cand is None:
                continue
            sig = _signature(cand)
            key = (sig, tuple((b.x, b.y) for b in cand.parking_blocks))
            if key in seen:
                continue
            if best is None or (cand.metrics.score, cand.metrics.actual_min_gap) > (
                best.metrics.score, best.metrics.actual_min_gap
            ):
                best = cand
                best_key = key
        if best is not None:
            seen.add(best_key)
            results.append(best)

    if not results:
        rng = random.Random(seed)
        fallback = _build_layout(project, STRATEGIES[0][0], rng)
        if fallback is not None:
            results.append(fallback)

    results.sort(key=lambda c: c.metrics.score, reverse=True)
    results = results[:max(1, n_candidates)]
    for idx, cand in enumerate(results, start=1):
        cand.id = f"AN-{idx:02d}"
        title = next((t for s, t in STRATEGIES if s == cand.strategy), cand.strategy)
        cand.title_ko = f"안 {idx:02d} · {title}"
        cand.description_ko = describe_candidate_ko(cand, project)
    return results
