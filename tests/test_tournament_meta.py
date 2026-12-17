import tempfile
import unittest
from pathlib import Path

from layout import config_path
from model.tournament_meta import TournamentMeta
from tests.helpers import write_tournament_yaml


def write_config(tournament_dir, text):
    path = config_path(tournament_dir)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


class TournamentMetaFromYamlTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.dir = Path(self._tmp.name)

    def test_requires_format_organizer_timecontrol_and_name(self):
        write_tournament_yaml(
            self.dir,
            format="Round Robin",
            organizer="Committee",
            timecontrol="90 min + 30s/move",
            name="Committee Cup",
        )
        meta = TournamentMeta.from_yaml(config_path(self.dir))
        self.assertEqual(meta.organizer, "Committee")
        self.assertEqual(meta.timecontrol, "90 min + 30s/move")
        self.assertEqual(meta.name, "Committee Cup")

    def test_missing_required_field_raises(self):
        write_config(self.dir, "format: Round Robin\n")
        with self.assertRaises(ValueError):
            TournamentMeta.from_yaml(config_path(self.dir))

    def test_missing_timecontrol_alone_raises(self):
        write_config(self.dir, "format: Round Robin\norganizer: Committee\nname: Committee Cup\n")
        with self.assertRaises(ValueError) as ctx:
            TournamentMeta.from_yaml(config_path(self.dir))
        self.assertIn("timecontrol", str(ctx.exception))

    def test_missing_name_alone_raises(self):
        write_config(self.dir, "format: Round Robin\norganizer: Committee\ntimecontrol: 90 min + 30s/move\n")
        with self.assertRaises(ValueError) as ctx:
            TournamentMeta.from_yaml(config_path(self.dir))
        self.assertIn("name", str(ctx.exception))

    def test_unknown_field_raises(self):
        write_tournament_yaml(self.dir, unexpected_field="oops")
        with self.assertRaises(ValueError):
            TournamentMeta.from_yaml(config_path(self.dir))

    def test_defaults(self):
        write_tournament_yaml(self.dir)
        meta = TournamentMeta.from_yaml(config_path(self.dir))
        self.assertEqual(meta.graphics, "SQL")
        self.assertEqual(meta.mode, "ORDERED")
        self.assertEqual(meta.tiebreaks, [])
        self.assertEqual(meta.win_points, 1.0)
        self.assertEqual(meta.draw_points, 0.5)
        self.assertEqual(meta.loss_points, 0.0)


class FormatNormalizationTests(unittest.TestCase):
    def test_accepts_any_spelling_or_casing(self):
        for spelling in ("Round Robin", "round-robin", "round_robin", "ROUND ROBIN", "  round   robin  "):
            meta = TournamentMeta(format=spelling, organizer="Committee", timecontrol="90 min + 30s/move", name="Test Tournament")
            self.assertEqual(meta.format, "Round-robin", msg=spelling)

    def test_unrecognized_format_passes_through_unchanged(self):
        meta = TournamentMeta(format="Swiss", organizer="Committee", timecontrol="90 min + 30s/move", name="Test Tournament")
        self.assertEqual(meta.format, "Swiss")


class GraphicsValidationTests(unittest.TestCase):
    def test_case_insensitive(self):
        meta = TournamentMeta(format="Round Robin", organizer="Committee", timecontrol="90 min + 30s/move", name="Test Tournament", graphics="box_drawing_light")
        self.assertEqual(meta.graphics, "BOX_DRAWING_LIGHT")

    def test_unknown_style_raises(self):
        with self.assertRaises(ValueError):
            TournamentMeta(format="Round Robin", organizer="Committee", timecontrol="90 min + 30s/move", name="Test Tournament", graphics="RAINBOW")


class ModeValidationTests(unittest.TestCase):
    def test_case_insensitive(self):
        meta = TournamentMeta(format="Round Robin", organizer="Committee", timecontrol="90 min + 30s/move", name="Test Tournament", mode="simultaneous")
        self.assertEqual(meta.mode, "SIMULTANEOUS")

    def test_unknown_mode_raises(self):
        with self.assertRaises(ValueError):
            TournamentMeta(format="Round Robin", organizer="Committee", timecontrol="90 min + 30s/move", name="Test Tournament", mode="KNOCKOUT")


class TiebreaksValidationTests(unittest.TestCase):
    def test_normalizes_case(self):
        meta = TournamentMeta(format="Round Robin", organizer="Committee", timecontrol="90 min + 30s/move", name="Test Tournament", tiebreaks=["wins", "wins_as_black"])
        self.assertEqual(meta.tiebreaks, ["WINS", "WINS_AS_BLACK"])

    def test_preserves_order(self):
        meta = TournamentMeta(
            format="Round Robin",
            organizer="Committee", timecontrol="90 min + 30s/move", name="Test Tournament",
            tiebreaks=["WINS_AS_BLACK", "WINS_VS_TIED", "WINS"],
        )
        self.assertEqual(meta.tiebreaks, ["WINS_AS_BLACK", "WINS_VS_TIED", "WINS"])

    def test_unknown_tiebreak_raises(self):
        with self.assertRaises(ValueError):
            TournamentMeta(format="Round Robin", organizer="Committee", timecontrol="90 min + 30s/move", name="Test Tournament", tiebreaks=["SONNEBORN_BERGER"])


if __name__ == "__main__":
    unittest.main()
