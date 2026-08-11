from render.page import render_page

MEDALS = ["🥇", "🥈", "🥉"]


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
    rows = [[p.player1, p.player2, p.result] for p in pairings]
    header_lines = [f"Format: {meta.format} | Players: {player_count}"]
    footer_lines = [f"Organized by: {meta.organizer}"]
    return render_page(
        f"ROUND {round_no} PAIRINGS",
        ["Player 1", "Player 2", "Result"],
        rows,
        header_lines=header_lines,
        footer_lines=footer_lines,
    )


def render_final_standings(meta, ranking):
    rows = []
    for i, (name, score) in enumerate(ranking):
        # Non-medal places are padded to line up with the icon + space of medal rows.
        place = f"{MEDALS[i]} {ordinal(i + 1)}" if i < len(MEDALS) else f"   {ordinal(i + 1)}"
        rows.append([place, name, score])
    header_lines = [f"Format: {meta.format} | Players: {len(ranking)}"]
    footer_lines = [f"Organized by: {meta.organizer}"]
    return render_page(
        "FINAL STANDINGS",
        ["Place", "Player", "Score"],
        rows,
        header_lines=header_lines,
        footer_lines=footer_lines,
    )
