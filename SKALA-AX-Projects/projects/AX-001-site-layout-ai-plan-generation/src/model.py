"""입력 스키마 및 배치 결과 데이터 모델."""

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
    setback: dict[str, float]
    max_coverage: float
    max_far: float
    max_height: float
    entrance: dict[str, Any]

    @property
    def area(self) -> float:
        return self.width * self.height

    @property
    def buildable_rect(self) -> tuple[float, float, float, float]:
        sb = self.setback
        x0 = sb["west"]
        y0 = sb["south"]
        x1 = self.width - sb["east"]
        y1 = self.height - sb["north"]
        return (x0, y0, x1, y1)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class BuildingSpec:
    id: str
    name: str
    footprint_w: float
    footprint_d: float
    floors: int
    required: bool = True

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class ParkingSpec:
    required_spaces: int
    space_area: float
    stall_w: float
    stall_d: float

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class Constraints:
    min_building_gap: float
    road_width: float

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class BuildingPlacement:
    building_id: str
    name: str
    x: float
    y: float
    w: float
    d: float
    floors: int
    rotation: int = 0

    @property
    def footprint_area(self) -> float:
        return self.w * self.d

    @property
    def floor_area(self) -> float:
        return self.w * self.d * self.floors

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class ParkingBlock:
    x: float
    y: float
    w: float
    d: float
    spaces: int

    @property
    def area(self) -> float:
        return self.w * self.d

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class LayoutMetrics:
    coverage: float
    far: float
    total_floor_area: float
    building_footprint_area: float
    parking_provided: int
    parking_required: int
    parking_ok: bool
    setback_ok: bool
    min_gap_ok: bool
    actual_min_gap: float
    overlap_free: bool
    constraints_satisfied: bool
    violations: list[str] = field(default_factory=list)
    score: float = 0.0

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class LayoutCandidate:
    id: str
    strategy: str
    title_ko: str
    description_ko: str
    placements: list[BuildingPlacement]
    parking_blocks: list[ParkingBlock]
    metrics: LayoutMetrics

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "strategy": self.strategy,
            "title_ko": self.title_ko,
            "description_ko": self.description_ko,
            "placements": [p.to_dict() for p in self.placements],
            "parking_blocks": [p.to_dict() for p in self.parking_blocks],
            "metrics": self.metrics.to_dict(),
        }


@dataclass
class ProjectInput:
    site: SiteSpec
    buildings: list[BuildingSpec]
    parking: ParkingSpec
    constraints: Constraints

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "ProjectInput":
        site_raw = data["site"]
        sb = site_raw["setback"]
        site = SiteSpec(
            name=str(site_raw["name"]),
            width=float(site_raw["width"]),
            height=float(site_raw["height"]),
            setback={k: float(sb[k]) for k in ("north", "south", "east", "west")},
            max_coverage=float(site_raw["max_coverage"]),
            max_far=float(site_raw["max_far"]),
            max_height=float(site_raw["max_height"]),
            entrance=dict(site_raw["entrance"]),
        )
        buildings = [
            BuildingSpec(
                id=str(b["id"]),
                name=str(b["name"]),
                footprint_w=float(b["footprint_w"]),
                footprint_d=float(b["footprint_d"]),
                floors=int(b["floors"]),
                required=bool(b.get("required", True)),
            )
            for b in data["buildings"]
        ]
        p = data["parking"]
        parking = ParkingSpec(
            required_spaces=int(p["required_spaces"]),
            space_area=float(p["space_area"]),
            stall_w=float(p["stall_w"]),
            stall_d=float(p["stall_d"]),
        )
        c = data["constraints"]
        constraints = Constraints(
            min_building_gap=float(c["min_building_gap"]),
            road_width=float(c["road_width"]),
        )
        obj = cls(site=site, buildings=buildings, parking=parking, constraints=constraints)
        obj.validate()
        return obj

    @classmethod
    def from_json(cls, path: str | Path) -> "ProjectInput":
        with open(path, "r", encoding="utf-8") as f:
            return cls.from_dict(json.load(f))

    def validate(self) -> None:
        s = self.site
        if s.width <= 0 or s.height <= 0:
            raise ValueError("대지 폭과 깊이는 0보다 커야 합니다.")
        if any(v < 0 for v in s.setback.values()):
            raise ValueError("세트백 값은 0 이상이어야 합니다.")
        x0, y0, x1, y1 = s.buildable_rect
        if x1 <= x0 or y1 <= y0:
            raise ValueError("세트백 합계가 대지 크기를 초과합니다.")
        if not 0 < s.max_coverage <= 1:
            raise ValueError("건폐율은 (0, 1] 범위여야 합니다.")
        if s.max_far <= 0 or s.max_height <= 0:
            raise ValueError("용적률과 최대 높이는 0보다 커야 합니다.")
        ent = s.entrance
        if ent["side"] not in ("south", "north", "east", "west"):
            raise ValueError("진입 방향은 south/north/east/west 중 하나여야 합니다.")
        if not (0 <= float(ent["x"]) <= s.width and 0 <= float(ent["y"]) <= s.height):
            raise ValueError("진입점이 대지 범위 밖입니다.")
        if not self.buildings:
            raise ValueError("건물 목록이 비어 있습니다.")
        bw, bh = x1 - x0, y1 - y0
        for b in self.buildings:
            if b.footprint_w <= 0 or b.footprint_d <= 0 or b.floors < 1:
                raise ValueError(f"건물 {b.id}의 규모가 올바르지 않습니다.")
            if not (b.footprint_w <= bw and b.footprint_d <= bh) and not (
                b.footprint_d <= bw and b.footprint_w <= bh
            ):
                raise ValueError(f"건물 {b.id}이(가) 건축가능영역에 들어가지 않습니다.")
        if self.parking.required_spaces < 0 or self.parking.space_area <= 0:
            raise ValueError("주차 조건이 올바르지 않습니다.")
        if self.constraints.min_building_gap < 0 or self.constraints.road_width <= 0:
            raise ValueError("간격/도로 폭 조건이 올바르지 않습니다.")

    def to_dict(self) -> dict[str, Any]:
        return {
            "site": self.site.to_dict(),
            "buildings": [b.to_dict() for b in self.buildings],
            "parking": self.parking.to_dict(),
            "constraints": self.constraints.to_dict(),
        }
