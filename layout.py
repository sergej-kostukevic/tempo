from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent / "data"


# Per-tournament directory layout, named after what each part is in a chess
# tournament: "setup" is the tournament's configuration, "entries" is the
# field of players, "protocols" are the round-by-round records of who played
# whom and how it ended, "standings" are the computed tables, and "pages" are
# the rendered announcements. Only the first three are ever read back.
def config_path(tournament_dir):
    return tournament_dir / "setup" / "tournament.yaml"


def starting_list_path(tournament_dir):
    return tournament_dir / "entries" / "starting_list.csv"


def pairings_path(tournament_dir, round_no):
    return tournament_dir / "protocols" / f"round_{round_no}_pairings.csv"


def standings_dir(tournament_dir):
    return tournament_dir / "standings"


def pages_dir(tournament_dir):
    return tournament_dir / "pages"


def preview_dir(tournament_dir):
    return pages_dir(tournament_dir) / "preview"
