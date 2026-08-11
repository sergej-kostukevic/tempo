from dataclasses import dataclass

WHITE_WINS = "1"
BLACK_WINS = "2"
DRAW = "0"


@dataclass
class Pairing:
    player1: str
    player2: str
    result: str = ""
