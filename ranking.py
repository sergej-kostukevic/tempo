#!/usr/bin/env python3
import sys
import unicodedata
from pathlib import Path

from model.tournament_meta import TournamentMeta

MEDALS = ["🥇", "🥈", "🥉"]


def ordinal(n):
    if 11 <= n % 100 <= 13:
        suffix = "th"
    else:
        suffix = {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")
    return f"{n}{suffix}"


def extract_ranking(csv_text):
    ranking = []
    for i, line in enumerate(csv_text.splitlines()):
        line = line.strip()
        if not line:
            continue
        _start_no, name, score = (p.strip() for p in line.split(",", 2))
        # Non-medal places are padded to line up with the icon + space of medal rows.
        place = f"{MEDALS[i]} {ordinal(i + 1)}" if i < len(MEDALS) else f"   {ordinal(i + 1)}"
        ranking.append((place, name, score))
    return ranking


# Emoji render as double-width in terminals even though they're a single
# codepoint, so plain len()-based padding misaligns columns that contain them.
EMOJI_RANGES = ((0x1F300, 0x1FAFF), (0x2600, 0x27BF))


def char_width(ch):
    if any(lo <= ord(ch) <= hi for lo, hi in EMOJI_RANGES):
        return 2
    return 2 if unicodedata.east_asian_width(ch) in ("W", "F") else 1


def display_width(s):
    return sum(char_width(c) for c in s)


def pad(s, width):
    return s + " " * (width - display_width(s))


def hline(widths, left="+", mid="+", right="+", fill="-"):
    return left + mid.join(fill * (w + 2) for w in widths) + right


def row(cells, widths):
    parts = [f" {pad(c, w)} " for c, w in zip(cells, widths)]
    return "|" + "|".join(parts) + "|"


def table_width(widths):
    return sum(widths) + 3 * len(widths) + 1


def widen_evenly(widths, target_width):
    extra = target_width - table_width(widths)
    if extra <= 0:
        return widths
    n = len(widths)
    share, remainder = divmod(extra, n)
    return [w + share + (1 if i < remainder else 0) for i, w in enumerate(widths)]


def boxed(text, width):
    return "|" + pad(f" {text}", width - 2) + "|"


def render_table(meta, ranking):
    headers = ["Place", "Player", "Score"]
    widths = [
        max(display_width(headers[0]), *(display_width(r[0]) for r in ranking)),
        max(display_width(headers[1]), *(display_width(r[1]) for r in ranking)),
        max(display_width(headers[2]), *(display_width(r[2]) for r in ranking)),
    ]

    banner_text = "FINAL STANDINGS"
    meta_line = f"Format: {meta.format} | Players: {len(ranking)}"
    organizer_line = f"Organized by: {meta.organizer}"

    width = max(
        table_width(widths),
        len(banner_text) + 4,
        len(meta_line) + 4,
        len(organizer_line) + 4,
    )
    widths = widen_evenly(widths, width)

    lines = []
    lines.append("=" * width)
    lines.append(f"|{banner_text.center(width - 2)}|")
    lines.append("=" * width)
    lines.append(boxed(meta_line, width))
    lines.append(hline(widths))
    lines.append(row(headers, widths))
    lines.append(hline(widths))
    for place, name, score in ranking:
        lines.append(row([place, name, score], widths))
    lines.append(hline(widths))
    lines.append(boxed(organizer_line, width))
    lines.append("=" * width)
    return "\n".join(lines)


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
    ranking = extract_ranking(csv_text)

    table = render_table(meta, ranking)
    print(table)

    out_file = tournament_dir / "tournament.txt"
    out_file.write_text(table + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
