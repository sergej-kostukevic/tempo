from render.style import SQL
from render.table import boxed, display_width, hline, row, table_width, widen_evenly

# Common look for every official info page (.txt): a banner, optional info
# blocks, the data table, and optional footer blocks.


def render_page(title, headers, rows, header_lines=None, footer_lines=None, tournament_name=None, style=SQL):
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

    f = style.frame
    t = style.table

    lines = [f.corner_top_left + f.horizontal * (width - 2) + f.corner_top_right]
    if tournament_name:
        lines.append(f"{f.vertical}{tournament_name.center(width - 2)}{f.vertical}")
    lines.append(f"{f.vertical}{title.center(width - 2)}{f.vertical}")
    lines.append(f.tee_left + f.horizontal * (width - 2) + f.tee_right)
    for line in header_lines:
        lines.append(boxed(line, width, f.vertical))
    lines.append(hline(widths, style.table_top_left, t.tee_down, style.table_top_right, t.horizontal))
    lines.append(row(headers, widths, t.vertical, style.table_row_outer))
    lines.append(hline(widths, style.table_mid_left, t.cross, style.table_mid_right, t.horizontal))
    for r in rows:
        lines.append(row(r, widths, t.vertical, style.table_row_outer))
    lines.append(hline(widths, style.table_bottom_left, t.tee_up, style.table_bottom_right, t.horizontal))
    for line in footer_lines:
        lines.append(boxed(line, width, f.vertical))
    lines.append(f.corner_bottom_left + f.horizontal * (width - 2) + f.corner_bottom_right)
    return "\n".join(lines)
