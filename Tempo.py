#!/usr/bin/env python3
import argparse
import dataclasses

from layout import (
    DATA_DIR,
    config_path,
    pages_dir,
    pairings_path,
    preview_dir,
    standings_dir,
    starting_list_path,
)
from model.csv_model import read_csv_rows, write_csv_rows
from model.pairing import Pairing
from model.player import Player
from model.standing import Standing
from model.tournament_meta import TournamentMeta
from pairings import generate_pairings, total_rounds
from render.style import STYLES
from render.templates import (
    render_current_standings,
    render_final_standings_from_standings,
    render_pairings,
    render_round_standings,
    render_starting_list,
)
from standings import compute_standings, points_for


def _write_report(tournament_dir, filename, table):
    # .txt pages are pure rendered output, never read back by this tool (only
    # the .csv protocols are), so they live apart from the tournament's
    # working data under pages/.
    print(table)
    out_dir = pages_dir(tournament_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / filename).write_text(table + "\n", encoding="utf-8")


def _write_standings_csv(tournament_dir, filename, standings):
    # Standings are derived from the pairings protocols and never read back,
    # so they stay out of protocols/, which holds only the schedules/results.
    out_dir = standings_dir(tournament_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    write_csv_rows(out_dir / filename, standings)


def _write_pairings(tournament_dir, meta, round_no, pairings, player_count):
    path = pairings_path(tournament_dir, round_no)
    path.parent.mkdir(parents=True, exist_ok=True)
    write_csv_rows(path, pairings)
    table = render_pairings(meta, round_no, pairings, player_count)
    _write_report(tournament_dir, f"round_{round_no}_pairings.txt", table)


def _rerender_pairings_txt(tournament_dir, meta, round_no, player_count):
    pairings = read_csv_rows(pairings_path(tournament_dir, round_no), Pairing)
    table = render_pairings(meta, round_no, pairings, player_count)
    _write_report(tournament_dir, f"round_{round_no}_pairings.txt", table)


def _write_round_standings(tournament_dir, meta, round_no, standings):
    _write_standings_csv(tournament_dir, f"round_{round_no}_standings.csv", standings)
    table = render_round_standings(meta, round_no, standings)
    _write_report(tournament_dir, f"round_{round_no}_standings.txt", table)


def _write_final_standings(tournament_dir, meta, standings):
    _write_standings_csv(tournament_dir, "final_standings.csv", standings)
    table = render_final_standings_from_standings(meta, standings)
    _write_report(tournament_dir, "final_standings.txt", table)


def _write_current_standings(tournament_dir, meta, standings):
    _write_standings_csv(tournament_dir, "current_standings.csv", standings)
    table = render_current_standings(meta, standings)
    _write_report(tournament_dir, "current_standings.txt", table)


def _write_preview(tournament_dir, meta, filename, render_with):
    # One file per page, containing every graphics style back to back
    # (labeled with its name) so they can all be compared at a glance.
    sections = [f"{style_name}\n{render_with(dataclasses.replace(meta, graphics=style_name))}" for style_name in STYLES]
    content = "\n\n".join(sections)
    out_dir = preview_dir(tournament_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / filename).write_text(content + "\n", encoding="utf-8")
    print(f"Wrote {out_dir / filename}")


def _write_graphics_preview(tournament_dir, meta, players):
    pairings = generate_pairings(players, 1)
    zero_standings = [Standing(p.name, 0, 0, 0, points_for(0, 0, 0, meta), place=1) for p in players]

    _write_preview(tournament_dir, meta, "starting_list_preview.txt", lambda m: render_starting_list(m, players))
    _write_preview(
        tournament_dir,
        meta,
        "round_1_pairings_preview.txt",
        lambda m: render_pairings(m, 1, pairings, len(players)),
    )
    _write_preview(
        tournament_dir,
        meta,
        "round_1_standings_preview.txt",
        lambda m: render_round_standings(m, 1, zero_standings),
    )


def cmd_init(tournament_dir, args):
    meta = TournamentMeta.from_yaml(config_path(tournament_dir))
    players = read_csv_rows(starting_list_path(tournament_dir), Player)

    starting_list_table = render_starting_list(meta, players)
    _write_report(tournament_dir, "starting_list.txt", starting_list_table)

    if args.with_graphics_preview:
        _write_graphics_preview(tournament_dir, meta, players)

    if meta.mode == "SIMULTANEOUS":
        # Every round's pairings are known upfront in a round robin, so schedule
        # them all now; players report results whenever they play, in any round.
        zero_standings = [Standing(p.name, 0, 0, 0, points_for(0, 0, 0, meta), place=1) for p in players]
        for round_no in range(1, total_rounds(len(players)) + 1):
            pairings = generate_pairings(players, round_no)
            _write_pairings(tournament_dir, meta, round_no, pairings, len(players))
            _write_round_standings(tournament_dir, meta, round_no, zero_standings)
        _write_current_standings(tournament_dir, meta, zero_standings)
        return

    pairings = generate_pairings(players, 1)
    _write_pairings(tournament_dir, meta, 1, pairings, len(players))


def _cmd_round_ordered(tournament_dir, meta, players, round_no):
    standings = compute_standings(players, tournament_dir, round_no, meta)

    # The organizer fills results into round_{round}_pairings.csv by hand; re-render
    # its .txt announcement now that the results are in (not earlier rounds' pages).
    _rerender_pairings_txt(tournament_dir, meta, round_no, len(players))
    _write_round_standings(tournament_dir, meta, round_no, standings)

    if round_no >= total_rounds(len(players)):
        _write_final_standings(tournament_dir, meta, standings)
        return

    next_round = round_no + 1
    pairings = generate_pairings(players, next_round)
    _write_pairings(tournament_dir, meta, next_round, pairings, len(players))


def _cmd_round_simultaneous(tournament_dir, meta, players):
    # All rounds' pairings already exist from init; players fill results into
    # any round's .csv whenever they play, so recompute every round from scratch.
    total = total_rounds(len(players))
    standings = None
    for round_no in range(1, total + 1):
        _rerender_pairings_txt(tournament_dir, meta, round_no, len(players))
        standings = compute_standings(players, tournament_dir, round_no, meta, allow_missing=True)
        _write_round_standings(tournament_dir, meta, round_no, standings)

    try:
        compute_standings(players, tournament_dir, total, meta, allow_missing=False)
    except ValueError:
        _write_current_standings(tournament_dir, meta, standings)
    else:
        _write_final_standings(tournament_dir, meta, standings)


def cmd_round(tournament_dir, args):
    meta = TournamentMeta.from_yaml(config_path(tournament_dir))
    players = read_csv_rows(starting_list_path(tournament_dir), Player)

    if meta.mode == "SIMULTANEOUS":
        _cmd_round_simultaneous(tournament_dir, meta, players)
        return

    if args.round is None:
        raise SystemExit("--round is required for the 'round' command")
    _cmd_round_ordered(tournament_dir, meta, players, args.round)


COMMANDS = {
    "init": cmd_init,
    "round": cmd_round,
}


def main():
    parser = argparse.ArgumentParser(description="Maintain a chess tournament.")
    parser.add_argument("--tournament", required=True, help="Tournament subdirectory under data/")
    parser.add_argument("--command", required=True, choices=sorted(COMMANDS), help="Command to run")
    parser.add_argument("--round", type=int, help="Round number (required by 'round' in ORDERED mode)")
    parser.add_argument(
        "--with-graphics-preview",
        action="store_true",
        help="With 'init': also write every graphics style side by side under pages/preview/",
    )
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
