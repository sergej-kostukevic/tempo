import yaml

from model.csv_model import write_csv_rows
from model.pairing import Pairing
from model.player import Player

# Former world chess champions, used as stand-ins throughout the test suite
# instead of real names.
CHAMPIONS = [
    "Wilhelm Steinitz",
    "Emanuel Lasker",
    "Jose Raul Capablanca",
    "Alexander Alekhine",
    "Max Euwe",
    "Mikhail Botvinnik",
    "Vasily Smyslov",
    "Mikhail Tal",
    "Tigran Petrosian",
    "Boris Spassky",
]


def write_tournament_yaml(tournament_dir, **overrides):
    data = {
        "format": "Round Robin",
        "organizer": "Test Committee",
        "timecontrol": "90 min + 30s/move",
        "name": "Test Tournament",
    }
    data.update(overrides)
    (tournament_dir / "tournament.yaml").write_text(yaml.safe_dump(data), encoding="utf-8")


def write_starting_list(tournament_dir, names):
    write_csv_rows(tournament_dir / "starting_list.csv", [Player(name) for name in names])


def write_pairings_csv(tournament_dir, round_no, games):
    # games: iterable of (white, black, result); result may be "" for unplayed.
    write_csv_rows(
        tournament_dir / f"round_{round_no}_pairings.csv",
        [Pairing(white, black, result) for white, black, result in games],
    )
