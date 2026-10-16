from __future__ import annotations
from dataclasses import dataclass, asdict

@dataclass(frozen=True)
class Event:
    step: int
    kind: str
    node: int | None
    magnitude: float
    detail: str = ""

    def to_dict(self) -> dict:
        return asdict(self)
