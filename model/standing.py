from dataclasses import dataclass


@dataclass
class Standing:
    name: str
    wins: int
    draws: int
    losses: int
    points: float
    place: int = 0
