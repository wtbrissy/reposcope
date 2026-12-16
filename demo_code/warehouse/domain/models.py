from dataclasses import dataclass

@dataclass(frozen=True)
class Reading:
    station: str
    value: float
