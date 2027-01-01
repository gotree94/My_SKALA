from __future__ import annotations
import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

@dataclass
class Drawing:
    id: str
    name: str
    discipline: str
    scale: str
    revision: str
    has_titleblock: bool
    has_north: bool
    has_dimensions: bool

@dataclass
class SpecItem:
    id: str
    title: str
    required: bool
    provided: bool
    note: str = ""

@dataclass
class Issue:
    severity: str
    code: str
    location: str
    message: str
    suggestion: str
    def to_dict(self): return asdict(self)

@dataclass
class ProjectInput:
    project_name: str
    drawings: list[Drawing]
    specs: list[SpecItem]
    required_disciplines: list[str]

    @classmethod
    def from_json(cls, path: str | Path) -> "ProjectInput":
        d = json.loads(Path(path).read_text(encoding="utf-8"))
        drawings = [Drawing(**x) for x in d["drawings"]]
        specs = [SpecItem(**x) for x in d["specs"]]
        return cls(d["project_name"], drawings, specs, list(d["required_disciplines"]))
    def to_dict(self):
        return {"project_name": self.project_name, "drawings":[asdict(x) for x in self.drawings],
                "specs":[asdict(x) for x in self.specs], "required_disciplines": self.required_disciplines}
