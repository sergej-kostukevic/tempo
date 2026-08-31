from render.table import boxed, display_width, hline, row, table_width, widen_evenly

# Common look for every official info page (.txt): a banner, optional info
# blocks, the data table, and optional footer blocks.


def render_page(title, headers, rows, header_lines=None, footer_lines=None, tournament_name=None):
    header_lines = header_lines or []
    footer_lines = footer_lines or []

    widths = [
        max(display_width(headers[i]), *(display_width(r[i]) for r in rows))
        if rows
        else display_width(headers[i])
        for i in range(len(headers))
    ]

    width = max(
        table_width(widths),
        display_width(title) + 4,
        display_width(tournament_name or "") + 4,
        *(display_width(line) + 4 for line in header_lines + footer_lines),
    )
    widths = widen_evenly(widths, width)

    lines = ["=" * width]
    if tournament_name:
        lines.append(f"|{tournament_name.center(width - 2)}|")
    lines.append(f"|{title.center(width - 2)}|")
    lines.append("=" * width)
    for line in header_lines:
        lines.append(boxed(line, width))
    lines.append(hline(widths))
    lines.append(row(headers, widths))
    lines.append(hline(widths))
    for r in rows:
        lines.append(row(r, widths))
    lines.append(hline(widths))
    for line in footer_lines:
        lines.append(boxed(line, width))
    lines.append("=" * width)
    return "\n".join(lines)
