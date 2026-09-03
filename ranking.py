#!/usr/bin/env python3
import sys
from pathlib import Path

from model.tournament_meta import TournamentMeta
from render.templates import render_final_standings
from standings import points_for


def extract_ranking(csv_text, meta):
    ranking = []
    prev_points = None
    place = 0
    for line in csv_text.splitlines():
        line = line.strip()
        if not line:
            continue
        _start_no, name, score = (p.strip() for p in line.split(",", 2))
        wins, draws, losses = (int(v) for v in score.split("-"))
        points = points_for(wins, draws, losses, meta)
        if points != prev_points:
            place = len(ranking) + 1
        prev_points = points
        ranking.append((place, name, score, points))
    return ranking


def default_tournament_dir(data_dir):
    subdirs = [p for p in data_dir.iterdir() if p.is_dir()]
    if len(subdirs) != 1:
        raise SystemExit(
            f"Specify a tournament directory: found {len(subdirs)} under {data_dir}"
        )
    return subdirs[0]


def main():
    data_dir = Path(__file__).resolve().parent / "data"
    tournament_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else default_tournament_dir(data_dir)

    meta = TournamentMeta.from_yaml(tournament_dir / "tournament.yaml")
    csv_text = (tournament_dir / "final_ranking.csv").read_text(encoding="utf-8")
    ranking = extract_ranking(csv_text, meta)

    table = render_final_standings(meta, ranking)
    print(table)

    out_file = tournament_dir / "tournament.txt"
    out_file.write_text(table + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
