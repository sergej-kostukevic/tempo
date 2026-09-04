from model.pairing import BLACK_WINS, DRAW, WHITE_WINS
from render.page import render_page
from render.style import STYLES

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
    rows = [[str(i + 1), player.name, player.note] for i, player in enumerate(players)]
    header_lines = [f"Format: {meta.format} | Players: {len(players)}", f"Time control: {meta.timecontrol}"]
    footer_lines = [f"Organized by: {meta.organizer}"]
    return render_page(
        "STARTING LIST",
        ["No", "Player", "Note"],
        rows,
        header_lines=header_lines,
        footer_lines=footer_lines,
        tournament_name=meta.name,
        style=STYLES[meta.graphics],
    )


def render_pairings(meta, round_no, pairings, player_count):
    rows = [[p.player1, format_result(p.result), p.player2] for p in pairings]
    header_lines = [f"Format: {meta.format} | Players: {player_count}", f"Time control: {meta.timecontrol}"]
    footer_lines = [f"Organized by: {meta.organizer}"]
    return render_page(
        f"ROUND {round_no} PAIRINGS",
        ["White", "Result", "Black"],
        rows,
        header_lines=header_lines,
        footer_lines=footer_lines,
        tournament_name=meta.name,
        style=STYLES[meta.graphics],
    )


def format_points(points):
    return f"{points:g}"


def _place(rank, show_medals):
    if not show_medals:
        return ordinal(rank)
    # Non-medal places are padded to line up with the icon + space of medal rows.
    return f"{MEDALS[rank - 1]} {ordinal(rank)}" if rank <= len(MEDALS) else f"   {ordinal(rank)}"


def _render_ranking_page(title, meta, ranking, show_medals):
    rows = []
    prev_place = None
    for place, name, score, points in ranking:
        # Tied with the row above (same resolved place): share it, blank cell instead of repeating it.
        label = _place(place, show_medals) if place != prev_place else ""
        prev_place = place
        rows.append([label, name, score, format_points(points)])
    header_lines = [f"Format: {meta.format} | Players: {len(ranking)}", f"Time control: {meta.timecontrol}"]
    footer_lines = [f"Organized by: {meta.organizer}"]
    return render_page(
        title,
        ["Place", "Player", "Score", "Pts."],
        rows,
        header_lines=header_lines,
        footer_lines=footer_lines,
        tournament_name=meta.name,
        style=STYLES[meta.graphics],
    )


def _standing_ranking(standings):
    return [(s.place, s.name, f"{s.wins}-{s.draws}-{s.losses}", s.points) for s in standings]


def render_final_standings(meta, ranking):
    # Medals are reserved for the final standings; round-by-round pages don't show them.
    return _render_ranking_page("FINAL STANDINGS", meta, ranking, show_medals=True)


def render_round_standings(meta, round_no, standings):
    return _render_ranking_page(
        f"STANDINGS AFTER ROUND {round_no}", meta, _standing_ranking(standings), show_medals=False
    )


def render_final_standings_from_standings(meta, standings):
    return render_final_standings(meta, _standing_ranking(standings))


def render_current_standings(meta, standings):
    # SIMULTANEOUS mode's running standings while games are still outstanding;
    # no medals since the tournament isn't over yet.
    return _render_ranking_page("CURRENT STANDINGS", meta, _standing_ranking(standings), show_medals=False)
