#!/usr/bin/env python3
import argparse
from pathlib import Path

from model.csv_model import read_csv_rows, write_csv_rows
from model.player import Player
from model.tournament_meta import TournamentMeta
from pairings import generate_round1_pairings
from render.templates import render_pairings, render_starting_list

DATA_DIR = Path(__file__).resolve().parent / "data"


def cmd_init(tournament_dir):
    meta = TournamentMeta.from_yaml(tournament_dir / "tournament.yaml")
    players = read_csv_rows(tournament_dir / "starting_list.csv", Player)

    starting_list_table = render_starting_list(meta, players)
    print(starting_list_table)
    (tournament_dir / "starting_list.txt").write_text(starting_list_table + "\n", encoding="utf-8")

    pairings = generate_round1_pairings(players)
    write_csv_rows(tournament_dir / "round_1_pairings.csv", pairings)

    pairings_table = render_pairings(meta, 1, pairings, len(players))
    print(pairings_table)
    (tournament_dir / "round_1_pairings.txt").write_text(pairings_table + "\n", encoding="utf-8")


COMMANDS = {
    "init": cmd_init,
}


def main():
    parser = argparse.ArgumentParser(description="Maintain a chess tournament.")
    parser.add_argument("--tournament", required=True, help="Tournament subdirectory under data/")
    parser.add_argument("--command", required=True, choices=sorted(COMMANDS), help="Command to run")
    args = parser.parse_args()

    tournament_dir = DATA_DIR / args.tournament
    if not tournament_dir.is_dir():
        raise SystemExit(f"Tournament directory not found: {tournament_dir}")

    COMMANDS[args.command](tournament_dir)


if __name__ == "__main__":
    main()
