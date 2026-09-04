import tempfile
import unittest
from pathlib import Path

from model.tournament_meta import TournamentMeta
from tests.helpers import write_tournament_yaml


class TournamentMetaFromYamlTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.dir = Path(self._tmp.name)

    def test_requires_format_and_organizer(self):
        write_tournament_yaml(self.dir, format="Round Robin", organizer="Committee")
        meta = TournamentMeta.from_yaml(self.dir / "tournament.yaml")
        self.assertEqual(meta.organizer, "Committee")

    def test_missing_required_field_raises(self):
        (self.dir / "tournament.yaml").write_text("format: Round Robin\n", encoding="utf-8")
        with self.assertRaises(ValueError):
            TournamentMeta.from_yaml(self.dir / "tournament.yaml")

    def test_unknown_field_raises(self):
        write_tournament_yaml(self.dir, unexpected_field="oops")
        with self.assertRaises(ValueError):
            TournamentMeta.from_yaml(self.dir / "tournament.yaml")

    def test_defaults(self):
        write_tournament_yaml(self.dir)
        meta = TournamentMeta.from_yaml(self.dir / "tournament.yaml")
        self.assertEqual(meta.name, "")
        self.assertEqual(meta.graphics, "SQL")
        self.assertEqual(meta.mode, "ORDERED")
        self.assertEqual(meta.tiebreaks, [])
        self.assertEqual(meta.win_points, 1.0)
        self.assertEqual(meta.draw_points, 0.5)
        self.assertEqual(meta.loss_points, 0.0)


class FormatNormalizationTests(unittest.TestCase):
    def test_accepts_any_spelling_or_casing(self):
        for spelling in ("Round Robin", "round-robin", "round_robin", "ROUND ROBIN", "  round   robin  "):
            meta = TournamentMeta(format=spelling, organizer="Committee")
            self.assertEqual(meta.format, "Round-robin", msg=spelling)

    def test_unrecognized_format_passes_through_unchanged(self):
        meta = TournamentMeta(format="Swiss", organizer="Committee")
        self.assertEqual(meta.format, "Swiss")


class GraphicsValidationTests(unittest.TestCase):
    def test_case_insensitive(self):
        meta = TournamentMeta(format="Round Robin", organizer="Committee", graphics="box_drawing_light")
        self.assertEqual(meta.graphics, "BOX_DRAWING_LIGHT")

    def test_unknown_style_raises(self):
        with self.assertRaises(ValueError):
            TournamentMeta(format="Round Robin", organizer="Committee", graphics="RAINBOW")


class ModeValidationTests(unittest.TestCase):
    def test_case_insensitive(self):
        meta = TournamentMeta(format="Round Robin", organizer="Committee", mode="simultaneous")
        self.assertEqual(meta.mode, "SIMULTANEOUS")

    def test_unknown_mode_raises(self):
        with self.assertRaises(ValueError):
            TournamentMeta(format="Round Robin", organizer="Committee", mode="KNOCKOUT")


class TiebreaksValidationTests(unittest.TestCase):
    def test_normalizes_case(self):
        meta = TournamentMeta(format="Round Robin", organizer="Committee", tiebreaks=["wins", "wins_as_black"])
        self.assertEqual(meta.tiebreaks, ["WINS", "WINS_AS_BLACK"])

    def test_preserves_order(self):
        meta = TournamentMeta(
            format="Round Robin",
            organizer="Committee",
            tiebreaks=["WINS_AS_BLACK", "WINS_VS_TIED", "WINS"],
        )
        self.assertEqual(meta.tiebreaks, ["WINS_AS_BLACK", "WINS_VS_TIED", "WINS"])

    def test_unknown_tiebreak_raises(self):
        with self.assertRaises(ValueError):
            TournamentMeta(format="Round Robin", organizer="Committee", tiebreaks=["SONNEBORN_BERGER"])


if __name__ == "__main__":
    unittest.main()
