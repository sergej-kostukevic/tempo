import unittest

from model.tournament_meta import GRAPHICS_STYLES
from render.style import (
    BOX_DRAWING_DOUBLE_FRAME_SOLID,
    BOX_DRAWING_HEAVY_FRAME,
    BOX_DRAWING_HEAVY_FRAME_SOLID,
    BOX_DRAWING_LIGHT,
    DOUBLE,
    HEAVY,
    LIGHT,
    STYLES,
)


class StylesRegistrySyncTests(unittest.TestCase):
    def test_styles_match_tournament_meta_graphics_styles(self):
        # These two lists are maintained by hand in separate files; keep them
        # in sync or tournament.yaml validation and rendering diverge.
        self.assertEqual(set(STYLES), GRAPHICS_STYLES)


class UniformStyleDefaultsTests(unittest.TestCase):
    def test_junction_glyphs_default_to_the_table_weight(self):
        self.assertEqual(BOX_DRAWING_LIGHT.table_top_left, LIGHT.tee_left)
        self.assertEqual(BOX_DRAWING_LIGHT.table_top_right, LIGHT.tee_right)
        self.assertEqual(BOX_DRAWING_LIGHT.table_mid_left, LIGHT.tee_left)
        self.assertEqual(BOX_DRAWING_LIGHT.table_mid_right, LIGHT.tee_right)
        self.assertEqual(BOX_DRAWING_LIGHT.table_bottom_left, LIGHT.tee_left)
        self.assertEqual(BOX_DRAWING_LIGHT.table_bottom_right, LIGHT.tee_right)
        self.assertEqual(BOX_DRAWING_LIGHT.table_row_outer, LIGHT.vertical)


class MixedWeightFrameStyleTests(unittest.TestCase):
    def test_frame_style_only_overrides_top_and_bottom_junctions(self):
        # Non-"_SOLID" frame styles narrow to the table's own weight at the
        # row/mid junctions -- only the top/bottom junctions to the frame differ.
        self.assertEqual(BOX_DRAWING_HEAVY_FRAME.table_top_left, "┞")
        self.assertEqual(BOX_DRAWING_HEAVY_FRAME.table_top_right, "┦")
        self.assertEqual(BOX_DRAWING_HEAVY_FRAME.table_bottom_left, "┟")
        self.assertEqual(BOX_DRAWING_HEAVY_FRAME.table_bottom_right, "┧")
        self.assertEqual(BOX_DRAWING_HEAVY_FRAME.table_mid_left, LIGHT.tee_left)
        self.assertEqual(BOX_DRAWING_HEAVY_FRAME.table_row_outer, LIGHT.vertical)

    def test_solid_frame_style_keeps_the_frame_wall_unbroken(self):
        self.assertEqual(BOX_DRAWING_HEAVY_FRAME_SOLID.table_row_outer, HEAVY.vertical)
        self.assertEqual(BOX_DRAWING_HEAVY_FRAME_SOLID.table_mid_left, "┠")
        self.assertEqual(BOX_DRAWING_HEAVY_FRAME_SOLID.table_mid_right, "┨")
        self.assertEqual(BOX_DRAWING_DOUBLE_FRAME_SOLID.table_row_outer, DOUBLE.vertical)
        self.assertEqual(BOX_DRAWING_DOUBLE_FRAME_SOLID.table_mid_left, "╟")
        self.assertEqual(BOX_DRAWING_DOUBLE_FRAME_SOLID.table_mid_right, "╢")


if __name__ == "__main__":
    unittest.main()
