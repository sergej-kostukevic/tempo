#!/usr/bin/env python3
import argparse
from pathlib import Path

from model.csv_model import read_csv_rows, write_csv_rows
from model.pairing import Pairing
from model.player import Player
from model.tournament_meta import TournamentMeta
from pairings import generate_pairings, total_rounds
from render.templates import (
    render_final_standings_from_standings,
    render_pairings,
    render_round_standings,
    render_starting_list,
)
from standings import compute_standings

DATA_DIR = Path(__file__).resolve().parent / "data"


def _write_pairings(tournament_dir, meta, round_no, pairings, player_count):
    write_csv_rows(tournament_dir / f"round_{round_no}_pairings.csv", pairings)
    table = render_pairings(meta, round_no, pairings, player_count)
    print(table)
    (tournament_dir / f"round_{round_no}_pairings.txt").write_text(table + "\n", encoding="utf-8")


def cmd_init(tournament_dir, args):
    meta = TournamentMeta.from_yaml(tournament_dir / "tournament.yaml")
    players = read_csv_rows(tournament_dir / "starting_list.csv", Player)

    starting_list_table = render_starting_list(meta, players)
    print(starting_list_table)
    (tournament_dir / "starting_list.txt").write_text(starting_list_table + "\n", encoding="utf-8")

    pairings = generate_pairings(players, 1)
    _write_pairings(tournament_dir, meta, 1, pairings, len(players))


def cmd_round(tournament_dir, args):
    if args.round is None:
        raise SystemExit("--round is required for the 'round' command")

    meta = TournamentMeta.from_yaml(tournament_dir / "tournament.yaml")
    players = read_csv_rows(tournament_dir / "starting_list.csv", Player)

    standings = compute_standings(players, tournament_dir, args.round, meta)

    # The organizer fills results into round_{round}_pairings.csv by hand; re-render
    # its .txt announcement now that the results are in (not earlier rounds' pages).
    played_pairings = read_csv_rows(tournament_dir / f"round_{args.round}_pairings.csv", Pairing)
    played_table = render_pairings(meta, args.round, played_pairings, len(players))
    print(played_table)
    (tournament_dir / f"round_{args.round}_pairings.txt").write_text(
        played_table + "\n", encoding="utf-8"
    )

    write_csv_rows(tournament_dir / f"round_{args.round}_standings.csv", standings)
    standings_table = render_round_standings(meta, args.round, standings)
    print(standings_table)
    (tournament_dir / f"round_{args.round}_standings.txt").write_text(
        standings_table + "\n", encoding="utf-8"
    )

    if args.round >= total_rounds(len(players)):
        final_table = render_final_standings_from_standings(meta, standings)
        print(final_table)
        write_csv_rows(tournament_dir / "final_standings.csv", standings)
        (tournament_dir / "final_standings.txt").write_text(final_table + "\n", encoding="utf-8")
        return

    next_round = args.round + 1
    pairings = generate_pairings(players, next_round)
    _write_pairings(tournament_dir, meta, next_round, pairings, len(players))


COMMANDS = {
    "init": cmd_init,
    "round": cmd_round,
}


def main():
    parser = argparse.ArgumentParser(description="Maintain a chess tournament.")
    parser.add_argument("--tournament", required=True, help="Tournament subdirectory under data/")
    parser.add_argument("--command", required=True, choices=sorted(COMMANDS), help="Command to run")
    parser.add_argument("--round", type=int, help="Round number (required by the 'round' command)")
    args = parser.parse_args()

    tournament_dir = DATA_DIR / args.tournament
    if not tournament_dir.is_dir():
        raise SystemExit(f"Tournament directory not found: {tournament_dir}")

    try:
        COMMANDS[args.command](tournament_dir, args)
    except ValueError as e:
        raise SystemExit(f"Error: {e}") from e


if __name__ == "__main__":
    main()
