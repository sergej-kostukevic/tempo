from dataclasses import dataclass


@dataclass
class Pairing:
    player1: str
    player2: str
    result: str = ""
