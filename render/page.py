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

    lines = [style.banner_horizontal * width]
    if tournament_name:
        lines.append(f"{style.banner_vertical}{tournament_name.center(width - 2)}{style.banner_vertical}")
    lines.append(f"{style.banner_vertical}{title.center(width - 2)}{style.banner_vertical}")
    lines.append(style.banner_horizontal * width)
    for line in header_lines:
        lines.append(boxed(line, width, style.banner_vertical))
    lines.append(hline(widths, *style.top, style.horizontal))
    lines.append(row(headers, widths, style.vertical))
    lines.append(hline(widths, *style.mid, style.horizontal))
    for r in rows:
        lines.append(row(r, widths, style.vertical))
    lines.append(hline(widths, *style.bottom, style.horizontal))
    for line in footer_lines:
        lines.append(boxed(line, width, style.banner_vertical))
    lines.append(style.banner_horizontal * width)
    return "\n".join(lines)
