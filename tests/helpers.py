import yaml

from layout import config_path, pairings_path, starting_list_path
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
    path = config_path(tournament_dir)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(data), encoding="utf-8")


def write_starting_list(tournament_dir, names):
    path = starting_list_path(tournament_dir)
    path.parent.mkdir(parents=True, exist_ok=True)
    write_csv_rows(path, [Player(name) for name in names])


def write_pairings_csv(tournament_dir, round_no, games):
    # games: iterable of (white, black, result); result may be "" for unplayed.
    path = pairings_path(tournament_dir, round_no)
    path.parent.mkdir(parents=True, exist_ok=True)
    write_csv_rows(
        path,
        [Pairing(white, black, result) for white, black, result in games],
    )
