import unittest

from render.table import boxed, char_width, display_width, hline, pad, row, table_width, widen_evenly


class DisplayWidthTests(unittest.TestCase):
    def test_plain_ascii(self):
        self.assertEqual(display_width("abc"), 3)

    def test_emoji_is_double_width(self):
        self.assertEqual(char_width("🥇"), 2)
        self.assertEqual(display_width("🥇 1st"), 2 + 1 + 3)

    def test_empty_string(self):
        self.assertEqual(display_width(""), 0)


class PadTests(unittest.TestCase):
    def test_pads_by_display_width_not_len(self):
        self.assertEqual(pad("🥇 1st", 10), "🥇 1st    ")

    def test_no_padding_when_already_at_width(self):
        self.assertEqual(pad("abc", 3), "abc")


class HlineTests(unittest.TestCase):
    def test_default_ascii(self):
        self.assertEqual(hline([3, 4]), "+-----+------+")

    def test_custom_glyphs(self):
        self.assertEqual(hline([2, 2], left="┌", mid="┬", right="┐", fill="─"), "┌────┬────┐")


class RowTests(unittest.TestCase):
    def test_default_outer_matches_vertical(self):
        self.assertEqual(row(["a", "bb"], [1, 2], vertical="|"), "| a | bb |")

    def test_custom_outer_glyph(self):
        self.assertEqual(row(["a", "bb"], [1, 2], vertical="|", outer="#"), "# a | bb #")


class TableWidthTests(unittest.TestCase):
    def test_formula(self):
        # Each column contributes width+2 (padding) plus 1 divider; +1 for the final edge.
        self.assertEqual(table_width([3, 4]), 3 + 4 + 3 * 2 + 1)


class WidenEvenlyTests(unittest.TestCase):
    def test_no_change_when_already_wide_enough(self):
        widths = [3, 4]
        self.assertEqual(widen_evenly(widths, table_width(widths)), widths)

    def test_no_change_when_target_is_narrower(self):
        widths = [3, 4]
        self.assertEqual(widen_evenly(widths, table_width(widths) - 5), widths)

    def test_distributes_extra_width_with_remainder_to_earlier_columns(self):
        # table_width([1, 1]) = 1+1+6+1 = 9; target 12 => 3 extra over 2 columns.
        self.assertEqual(widen_evenly([1, 1], 12), [3, 2])


class BoxedTests(unittest.TestCase):
    def test_wraps_and_pads_text(self):
        self.assertEqual(boxed("hi", 8, vertical="|"), "| hi   |")


if __name__ == "__main__":
    unittest.main()
