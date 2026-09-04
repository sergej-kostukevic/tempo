import unittest

from render.page import render_page
from render.style import BOX_DRAWING_HEAVY_FRAME, SQL
from render.table import display_width

HEADERS = ["Place", "Player"]
ROWS = [["1st", "Wilhelm Steinitz"], ["2nd", "Emanuel Lasker"]]


class RenderPageStructureTests(unittest.TestCase):
    def test_every_line_has_equal_display_width(self):
        table = render_page("STANDINGS", HEADERS, ROWS, style=SQL)
        widths = {display_width(line) for line in table.splitlines()}
        self.assertEqual(len(widths), 1)

    def test_tournament_name_omitted_when_not_given(self):
        table = render_page("STANDINGS", HEADERS, ROWS, style=SQL)
        self.assertNotIn("Test Cup", table)
        self.assertEqual(table.splitlines()[1].strip("=| "), "STANDINGS")

    def test_tournament_name_shown_above_title_when_given(self):
        table = render_page("STANDINGS", HEADERS, ROWS, tournament_name="Test Cup", style=SQL)
        lines = table.splitlines()
        self.assertIn("Test Cup", lines[1])
        self.assertIn("STANDINGS", lines[2])


class RenderPageGoldenOutputTests(unittest.TestCase):
    def test_sql_style_with_footer(self):
        table = render_page(
            "STANDINGS",
            HEADERS,
            ROWS,
            footer_lines=["Organized by: Test Committee"],
            style=SQL,
        )
        expected = (
            "================================\n"
            "|          STANDINGS           |\n"
            "================================\n"
            "+---------+--------------------+\n"
            "| Place   | Player             |\n"
            "+---------+--------------------+\n"
            "| 1st     | Wilhelm Steinitz   |\n"
            "| 2nd     | Emanuel Lasker     |\n"
            "+---------+--------------------+\n"
            "| Organized by: Test Committee |\n"
            "================================"
        )
        self.assertEqual(table, expected)

    def test_mixed_weight_frame_style_with_tournament_name(self):
        table = render_page(
            "STANDINGS",
            HEADERS,
            ROWS,
            tournament_name="Test Cup",
            style=BOX_DRAWING_HEAVY_FRAME,
        )
        expected = (
            "┏━━━━━━━━━━━━━━━━━━━━━━━━━━┓\n"
            "┃         Test Cup         ┃\n"
            "┃        STANDINGS         ┃\n"
            "┣━━━━━━━━━━━━━━━━━━━━━━━━━━┫\n"
            "┞───────┬──────────────────┦\n"
            "│ Place │ Player           │\n"
            "├───────┼──────────────────┤\n"
            "│ 1st   │ Wilhelm Steinitz │\n"
            "│ 2nd   │ Emanuel Lasker   │\n"
            "┟───────┴──────────────────┧\n"
            "┗━━━━━━━━━━━━━━━━━━━━━━━━━━┛"
        )
        self.assertEqual(table, expected)


if __name__ == "__main__":
    unittest.main()
