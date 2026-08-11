from model.pairing import BLACK_WINS, DRAW, WHITE_WINS
from render.page import render_page

MEDALS = ["🥇", "🥈", "🥉"]

RESULT_DISPLAY = {WHITE_WINS: "1-0", BLACK_WINS: "0-1", DRAW: "½-½"}


def format_result(result):
    return RESULT_DISPLAY.get(result, result)


def ordinal(n):
    if 11 <= n % 100 <= 13:
        suffix = "th"
    else:
        suffix = {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")
    return f"{n}{suffix}"


def render_starting_list(meta, players):
    rows = [[str(i + 1), player.name] for i, player in enumerate(players)]
    header_lines = [f"Format: {meta.format} | Players: {len(players)}"]
    footer_lines = [f"Organized by: {meta.organizer}"]
    return render_page(
        "STARTING LIST", ["No", "Player"], rows, header_lines=header_lines, footer_lines=footer_lines
    )


def render_pairings(meta, round_no, pairings, player_count):
    rows = [[p.player1, p.player2, format_result(p.result)] for p in pairings]
    header_lines = [f"Format: {meta.format} | Players: {player_count}"]
    footer_lines = [f"Organized by: {meta.organizer}"]
    return render_page(
        f"ROUND {round_no} PAIRINGS",
        ["White", "Black", "Result"],
        rows,
        header_lines=header_lines,
        footer_lines=footer_lines,
    )


def format_points(points):
    return f"{points:g}"


def _render_ranking_page(title, meta, ranking):
    rows = []
    for i, (name, score, points) in enumerate(ranking):
        # Non-medal places are padded to line up with the icon + space of medal rows.
        place = f"{MEDALS[i]} {ordinal(i + 1)}" if i < len(MEDALS) else f"   {ordinal(i + 1)}"
        rows.append([place, name, score, format_points(points)])
    header_lines = [f"Format: {meta.format} | Players: {len(ranking)}"]
    footer_lines = [f"Organized by: {meta.organizer}"]
    return render_page(
        title,
        ["Place", "Player", "Score", "Pts."],
        rows,
        header_lines=header_lines,
        footer_lines=footer_lines,
    )


def render_final_standings(meta, ranking):
    return _render_ranking_page("FINAL STANDINGS", meta, ranking)


def render_round_standings(meta, round_no, standings):
    ranking = [(s.name, f"{s.wins}-{s.draws}-{s.losses}", s.points) for s in standings]
    return _render_ranking_page(f"STANDINGS AFTER ROUND {round_no}", meta, ranking)
