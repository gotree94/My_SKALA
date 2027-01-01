"""배치안 지표 계산 및 제약 충족 평가."""

from __future__ import annotations

import math

from .model import (
    BuildingPlacement,
    LayoutMetrics,
    ParkingBlock,
    ProjectInput,
)

FLOOR_HEIGHT = 3.0
EPS = 1e-6


def _overlap(ax: float, ay: float, aw: float, ad: float,
             bx: float, by: float, bw: float, bd: float) -> bool:
    return (
        ax < bx + bw - EPS and bx < ax + aw - EPS
        and ay < by + bd - EPS and by < ay + ad - EPS
    )


def _edge_gap(a: BuildingPlacement, b: BuildingPlacement) -> float:
    dx = max(0.0, a.x - (b.x + b.w), b.x - (a.x + a.w))
    dy = max(0.0, a.y - (b.y + b.d), b.y - (a.y + a.d))
    return math.hypot(dx, dy)


def evaluate(
    placements: list[BuildingPlacement],
    parking_blocks: list[ParkingBlock],
    project: ProjectInput,
) -> LayoutMetrics:
    site = project.site
    x0, y0, x1, y1 = site.buildable_rect
    area = site.area
    violations: list[str] = []

    footprint_area = sum(p.footprint_area for p in placements)
    total_floor_area = sum(p.floor_area for p in placements)
    coverage = footprint_area / area
    far = total_floor_area / area
    parking_provided = sum(b.spaces for b in parking_blocks)
    parking_required = project.parking.required_spaces

    setback_ok = all(
        p.x >= x0 - EPS and p.y >= y0 - EPS
        and p.x + p.w <= x1 + EPS and p.y + p.d <= y1 + EPS
        for p in placements
    ) and all(
        b.x >= -EPS and b.y >= -EPS
        and b.x + b.w <= site.width + EPS and b.y + b.d <= site.height + EPS
        for b in parking_blocks
    )
    if not setback_ok:
        violations.append("세트백(건축가능영역) 또는 대지 경계를 벗어난 배치가 있습니다.")

    overlap_free = True
    for i, a in enumerate(placements):
        for b in placements[i + 1:]:
            if _overlap(a.x, a.y, a.w, a.d, b.x, b.y, b.w, b.d):
                overlap_free = False
        for pb in parking_blocks:
            if _overlap(a.x, a.y, a.w, a.d, pb.x, pb.y, pb.w, pb.d):
                overlap_free = False
    for i, a in enumerate(parking_blocks):
        for b in parking_blocks[i + 1:]:
            if _overlap(a.x, a.y, a.w, a.d, b.x, b.y, b.w, b.d):
                overlap_free = False
    if not overlap_free:
        violations.append("건물 간 또는 건물-주차 구역 간 겹침이 발생했습니다.")

    gaps = [
        _edge_gap(a, b)
        for i, a in enumerate(placements)
        for b in placements[i + 1:]
    ]
    actual_min_gap = min(gaps) if gaps else project.constraints.min_building_gap
    min_gap_ok = actual_min_gap >= project.constraints.min_building_gap - EPS
    if not min_gap_ok:
        violations.append(
            f"최소 건물 간격 미달: {actual_min_gap:.1f}m < {project.constraints.min_building_gap:.1f}m"
        )

    parking_ok = parking_provided >= parking_required
    if not parking_ok:
        violations.append(f"주차면 부족: {parking_provided}/{parking_required}면")

    coverage_ok = coverage <= site.max_coverage + EPS
    if not coverage_ok:
        violations.append(f"건폐율 초과: {coverage * 100:.1f}% > {site.max_coverage * 100:.1f}%")

    far_ok = far <= site.max_far + EPS
    if not far_ok:
        violations.append(f"용적률 초과: {far:.2f} > {site.max_far:.2f}")

    height_ok = all(p.floors * FLOOR_HEIGHT <= site.max_height + EPS for p in placements)
    if not height_ok:
        violations.append(f"건물 높이 초과: 최대 {site.max_height:.1f}m")

    checks = [
        ("setback_ok", setback_ok, 15),
        ("overlap_free", overlap_free, 20),
        ("min_gap_ok", min_gap_ok, 15),
        ("parking_ok", parking_ok, 15),
        ("coverage_ok", coverage_ok, 12),
        ("far_ok", far_ok, 12),
        ("height_ok", height_ok, 11),
    ]
    score = round(sum(w for _, ok, w in checks if ok), 2)
    constraints_satisfied = all(ok for _, ok, _ in checks)

    return LayoutMetrics(
        coverage=coverage,
        far=far,
        total_floor_area=total_floor_area,
        building_footprint_area=footprint_area,
        parking_provided=parking_provided,
        parking_required=parking_required,
        parking_ok=parking_ok,
        setback_ok=setback_ok,
        min_gap_ok=min_gap_ok,
        actual_min_gap=actual_min_gap,
        overlap_free=overlap_free,
        constraints_satisfied=constraints_satisfied,
        violations=violations,
        score=score,
    )


def format_metrics_ko(metrics: LayoutMetrics) -> str:
    parts = [
        f"건폐율 {metrics.coverage * 100:.1f}%",
        f"용적률 {metrics.far:.2f}",
        f"주차 {metrics.parking_provided}/{metrics.parking_required}면",
        f"최소 건물 간격 {metrics.actual_min_gap:.1f}m",
        f"종합점수 {metrics.score:.0f}/100",
    ]
    status = "제약 충족" if metrics.constraints_satisfied else "제약 미충족"
    return f"[{status}] " + " | ".join(parts)
