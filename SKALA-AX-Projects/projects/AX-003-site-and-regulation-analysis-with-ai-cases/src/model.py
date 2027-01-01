"""AX-003 대지·법규 분석 입력/결과 모델."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any


@dataclass
class Site:
    name: str
    address: str
    zone: str
    area_sqm: float
    width: float
    depth: float
    road_width: float
    slope_pct: float

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class Regulation:
    zone: str
    max_coverage: float
    max_far: float
    max_height: float
    front_setback: float
    side_setback: float
    rear_setback: float
    min_parking_per_100sqm: float

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class Plan:
    name: str
    building_area: float
    gross_floor_area: float
    floors: int
    height: float
    parking_spaces: int
    front_setback: float
    side_setback: float
    rear_setback: float

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class Case:
    id: str
    name: str
    zone: str
    area_sqm: float
    coverage: float
    far: float
    parking_per_100sqm: float
    outcome: str
    lesson: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class CheckResult:
    name: str
    value: str
    limit: str
    status: str
    message: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class AnalysisResult:
    checks: list[CheckResult]
    case_matches: list[dict[str, Any]]
    opportunities: list[str]
    risks: list[str]
    summary_ko: str
    score: float

    def to_dict(self) -> dict[str, Any]:
        return {
            "checks": [c.to_dict() for c in self.checks],
            "case_matches": self.case_matches,
            "opportunities": self.opportunities,
            "risks": self.risks,
            "summary_ko": self.summary_ko,
            "score": self.score,
        }


@dataclass
class ProjectInput:
    site: Site
    regulation: Regulation
    plan: Plan
    cases: list[Case]

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "ProjectInput":
        s = data["site"]
        r = data["regulation"]
        p = data["plan"]
        site = Site(str(s["name"]), str(s["address"]), str(s["zone"]),
                    float(s["area_sqm"]), float(s["width"]), float(s["depth"]),
                    float(s["road_width"]), float(s["slope_pct"]))
        reg = Regulation(str(r["zone"]), float(r["max_coverage"]), float(r["max_far"]),
                         float(r["max_height"]), float(r["front_setback"]),
                         float(r["side_setback"]), float(r["rear_setback"]),
                         float(r["min_parking_per_100sqm"]))
        plan = Plan(str(p["name"]), float(p["building_area"]), float(p["gross_floor_area"]),
                    int(p["floors"]), float(p["height"]), int(p["parking_spaces"]),
                    float(p["front_setback"]), float(p["side_setback"]), float(p["rear_setback"]))
        cases = [Case(str(c["id"]), str(c["name"]), str(c["zone"]), float(c["area_sqm"]),
                      float(c["coverage"]), float(c["far"]), float(c["parking_per_100sqm"]),
                      str(c["outcome"]), str(c["lesson"])) for c in data.get("cases", [])]
        obj = cls(site, reg, plan, cases)
        obj.validate()
        return obj

    @classmethod
    def from_json(cls, path: str | Path) -> "ProjectInput":
        with open(path, "r", encoding="utf-8") as f:
            return cls.from_dict(json.load(f))

    def validate(self) -> None:
        if self.site.area_sqm <= 0 or self.site.width <= 0 or self.site.depth <= 0:
            raise ValueError("대지 정보가 올바르지 않습니다.")
        if not 0 < self.regulation.max_coverage <= 1 or self.regulation.max_far <= 0:
            raise ValueError("법규 기준값이 올바르지 않습니다.")
        if self.plan.building_area <= 0 or self.plan.gross_floor_area <= 0:
            raise ValueError("계획 규모가 올바르지 않습니다.")

    def to_dict(self) -> dict[str, Any]:
        return {"site": self.site.to_dict(), "regulation": self.regulation.to_dict(),
                "plan": self.plan.to_dict(), "cases": [c.to_dict() for c in self.cases]}
