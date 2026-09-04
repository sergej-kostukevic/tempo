import tempfile
import unittest
from pathlib import Path

from model.csv_model import read_csv_rows, write_csv_rows
from model.pairing import Pairing
from model.player import Player
from model.standing import Standing


class ReadCsvRowsTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.dir = Path(self._tmp.name)

    def test_reads_full_rows(self):
        path = self.dir / "players.csv"
        path.write_text("Emanuel Lasker, lasker@lichess.org\nJose Raul Capablanca, capa@lichess.org\n", encoding="utf-8")
        players = read_csv_rows(path, Player)
        self.assertEqual(players, [Player("Emanuel Lasker", "lasker@lichess.org"), Player("Jose Raul Capablanca", "capa@lichess.org")])

    def test_optional_trailing_field_defaults_when_omitted(self):
        path = self.dir / "players.csv"
        path.write_text("Wilhelm Steinitz\nEmanuel Lasker\n", encoding="utf-8")
        players = read_csv_rows(path, Player)
        self.assertEqual(players, [Player("Wilhelm Steinitz"), Player("Emanuel Lasker")])

    def test_blank_lines_are_skipped(self):
        path = self.dir / "players.csv"
        path.write_text("Wilhelm Steinitz\n\n\nEmanuel Lasker\n", encoding="utf-8")
        players = read_csv_rows(path, Player)
        self.assertEqual(len(players), 2)

    def test_casts_field_types(self):
        path = self.dir / "pairings.csv"
        path.write_text("Wilhelm Steinitz, Emanuel Lasker, 1\n", encoding="utf-8")
        pairings = read_csv_rows(path, Pairing)
        self.assertEqual(pairings, [Pairing("Wilhelm Steinitz", "Emanuel Lasker", "1")])

    def test_note_with_comma_is_not_split(self):
        # maxsplit is field-count - 1, so a comma inside the last field's value survives.
        path = self.dir / "players.csv"
        path.write_text("Wilhelm Steinitz, Vienna, Austria\n", encoding="utf-8")
        players = read_csv_rows(path, Player)
        self.assertEqual(players, [Player("Wilhelm Steinitz", "Vienna, Austria")])


class WriteCsvRowsTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.dir = Path(self._tmp.name)

    def test_round_trip(self):
        path = self.dir / "standings.csv"
        standings = [
            Standing("Wilhelm Steinitz", 2, 0, 1, 2.0, place=1),
            Standing("Emanuel Lasker", 1, 1, 1, 1.5, place=2),
        ]
        write_csv_rows(path, standings)
        self.assertEqual(read_csv_rows(path, Standing), standings)

    def test_writes_comma_space_separated_fields(self):
        path = self.dir / "pairings.csv"
        write_csv_rows(path, [Pairing("Wilhelm Steinitz", "Emanuel Lasker", "1")])
        self.assertEqual(path.read_text(encoding="utf-8"), "Wilhelm Steinitz, Emanuel Lasker, 1\n")


if __name__ == "__main__":
    unittest.main()
