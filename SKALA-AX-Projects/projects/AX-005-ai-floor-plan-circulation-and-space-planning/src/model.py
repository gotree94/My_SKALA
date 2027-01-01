from __future__ import annotations
import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

@dataclass
class RoomReq:
    id: str; name: str; area: float; zone: str; adjacency: list[str]

@dataclass
class FloorInput:
    name: str; width: float; depth: float; corridor_width: float
    rooms: list[RoomReq]
    @classmethod
    def from_json(cls, path: str|Path):
        d=json.loads(Path(path).read_text(encoding='utf-8'))
        rooms=[RoomReq(**r) for r in d['rooms']]
        f=d['floor']; return cls(f['name'], float(f['width']), float(f['depth']), float(f['corridor_width']), rooms)
    def to_dict(self): return {"floor":{"name":self.name,"width":self.width,"depth":self.depth,"corridor_width":self.corridor_width},"rooms":[asdict(r) for r in self.rooms]}

@dataclass
class Placement:
    room_id:str; name:str; x:float; y:float; w:float; h:float; zone:str
    def to_dict(self): return asdict(self)
