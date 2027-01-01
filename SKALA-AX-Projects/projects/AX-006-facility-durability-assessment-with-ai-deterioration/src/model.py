from __future__ import annotations
import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

@dataclass
class Component:
    id: str
    name: str
    type: str
    env: str
    age_years: float
    design_life: float
    cover_mm: float
    carbonation_mm: float
    chloride_pct: float
    crack_width_mm: float
    spall_pct: float
    rebar_corrosion_pct: float

@dataclass
class ProjectInput:
    facility_name: str
    inspection_date: str
    components: list[Component]

    @classmethod
    def from_json(cls, path: str|Path):
        d=json.loads(Path(path).read_text(encoding='utf-8'))
        comps=[Component(**c) for c in d['components']]
        return cls(d['facility_name'], d['inspection_date'], comps)
    def to_dict(self):
        return {"facility_name":self.facility_name,"inspection_date":self.inspection_date,
                "components":[asdict(c) for c in self.components]}

@dataclass
class Assessment:
    component_id: str
    name: str
    deterioration_index: float
    grade: str
    remaining_life_years: float
    priority: str
    actions: list[str]
    factors: dict[str, float]
    def to_dict(self): return asdict(self)