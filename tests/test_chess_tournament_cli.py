import argparse
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import ChessTournament
from model.csv_model import read_csv_rows
from model.pairing import Pairing
from model.standing import Standing
from tests.helpers import CHAMPIONS, write_pairings_csv, write_starting_list, write_tournament_yaml


def namespace(**kwargs):
    return argparse.Namespace(**kwargs)


class OrderedModeTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.dir = Path(self._tmp.name)
        self.names = CHAMPIONS[:5]  # odd count -> exercises the bye round
        write_tournament_yaml(self.dir)
        write_starting_list(self.dir, self.names)

    def test_init_writes_starting_list_and_round_1_only(self):
        ChessTournament.cmd_init(self.dir, namespace(with_graphics_preview=False))
        self.assertTrue((self.dir / "starting_list.csv").exists())
        self.assertTrue((self.dir / "reports" / "txt" / "starting_list.txt").exists())
        self.assertTrue((self.dir / "round_1_pairings.csv").exists())
        self.assertTrue((self.dir / "reports" / "txt" / "round_1_pairings.txt").exists())
        self.assertFalse((self.dir / "round_2_pairings.csv").exists())

    def test_round_without_round_number_is_rejected(self):
        ChessTournament.cmd_init(self.dir, namespace(with_graphics_preview=False))
        with self.assertRaises(SystemExit):
            ChessTournament.cmd_round(self.dir, namespace(round=None))

    def test_full_tournament_reaches_final_standings_with_medals(self):
        ChessTournament.cmd_init(self.dir, namespace(with_graphics_preview=False))
        total_rounds = ChessTournament.total_rounds(len(self.names))

        for round_no in range(1, total_rounds + 1):
            pairings = read_csv_rows(self.dir / f"round_{round_no}_pairings.csv", Pairing)
            write_pairings_csv(
                self.dir, round_no, [(p.player1, p.player2, "1") for p in pairings]
            )
            ChessTournament.cmd_round(self.dir, namespace(round=round_no))

            if round_no < total_rounds:
                self.assertTrue((self.dir / f"round_{round_no + 1}_pairings.csv").exists())

        self.assertTrue((self.dir / "final_standings.csv").exists())
        final = read_csv_rows(self.dir / "final_standings.csv", Standing)
        self.assertEqual(len(final), len(self.names))
        self.assertEqual(final[0].place, 1)
        self.assertEqual([s.place for s in final], sorted(s.place for s in final))
        self.assertIn("🥇", (self.dir / "reports" / "txt" / "final_standings.txt").read_text(encoding="utf-8"))

    def test_missing_result_blocks_advancing_the_round(self):
        ChessTournament.cmd_init(self.dir, namespace(with_graphics_preview=False))
        with self.assertRaises(ValueError):
            ChessTournament.cmd_round(self.dir, namespace(round=1))

    def test_invalid_result_code_raises(self):
        ChessTournament.cmd_init(self.dir, namespace(with_graphics_preview=False))
        pairings = read_csv_rows(self.dir / "round_1_pairings.csv", Pairing)
        write_pairings_csv(self.dir, 1, [(p.player1, p.player2, "9") for p in pairings])
        with self.assertRaises(ValueError):
            ChessTournament.cmd_round(self.dir, namespace(round=1))

    def test_graphics_preview_writes_every_style(self):
        ChessTournament.cmd_init(self.dir, namespace(with_graphics_preview=True))
        preview_dir = self.dir / "reports" / "txt" / "preview"
        for filename in ("starting_list_preview.txt", "round_1_pairings_preview.txt", "round_1_standings_preview.txt"):
            content = (preview_dir / filename).read_text(encoding="utf-8")
            for style_name in ChessTournament.STYLES:
                self.assertIn(style_name, content, msg=filename)


class SimultaneousModeTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.dir = Path(self._tmp.name)
        self.names = CHAMPIONS[:4]  # even count -> no byes
        write_tournament_yaml(self.dir, mode="SIMULTANEOUS")
        write_starting_list(self.dir, self.names)

    def test_init_schedules_every_round_up_front_all_tied(self):
        ChessTournament.cmd_init(self.dir, namespace(with_graphics_preview=False))
        total_rounds = ChessTournament.total_rounds(len(self.names))
        for round_no in range(1, total_rounds + 1):
            self.assertTrue((self.dir / f"round_{round_no}_pairings.csv").exists())
            standings = read_csv_rows(self.dir / f"round_{round_no}_standings.csv", Standing)
            self.assertEqual({s.place for s in standings}, {1})
        self.assertTrue((self.dir / "current_standings.csv").exists())
        self.assertFalse((self.dir / "final_standings.csv").exists())

    def test_partial_results_update_current_standings_not_final(self):
        ChessTournament.cmd_init(self.dir, namespace(with_graphics_preview=False))
        pairings = read_csv_rows(self.dir / "round_2_pairings.csv", Pairing)
        write_pairings_csv(self.dir, 2, [(p.player1, p.player2, "1") for p in pairings])

        ChessTournament.cmd_round(self.dir, namespace(round=None))

        self.assertTrue((self.dir / "current_standings.csv").exists())
        self.assertFalse((self.dir / "final_standings.csv").exists())
        current = {s.name: s for s in read_csv_rows(self.dir / "current_standings.csv", Standing)}
        winners = {p.player1 for p in pairings}
        for name, standing in current.items():
            self.assertEqual(standing.points > 0, name in winners)

    def test_completing_every_round_produces_final_standings(self):
        ChessTournament.cmd_init(self.dir, namespace(with_graphics_preview=False))
        total_rounds = ChessTournament.total_rounds(len(self.names))
        for round_no in range(1, total_rounds + 1):
            pairings = read_csv_rows(self.dir / f"round_{round_no}_pairings.csv", Pairing)
            write_pairings_csv(self.dir, round_no, [(p.player1, p.player2, "1") for p in pairings])

        ChessTournament.cmd_round(self.dir, namespace(round=None))

        self.assertTrue((self.dir / "final_standings.csv").exists())
        self.assertIn("🥇", (self.dir / "reports" / "txt" / "final_standings.txt").read_text(encoding="utf-8"))

    def test_round_number_is_ignored_in_simultaneous_mode(self):
        ChessTournament.cmd_init(self.dir, namespace(with_graphics_preview=False))
        # Should not raise even though --round wasn't supplied/required.
        ChessTournament.cmd_round(self.dir, namespace(round=None))


class MainEntryPointTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.data_dir = Path(self._tmp.name)
        self.tournament_dir = self.data_dir / "steinitz_memorial"
        self.tournament_dir.mkdir()
        write_tournament_yaml(self.tournament_dir)
        write_starting_list(self.tournament_dir, CHAMPIONS[:3])
        self._patch = patch.object(ChessTournament, "DATA_DIR", self.data_dir)
        self._patch.start()
        self.addCleanup(self._patch.stop)

    def _run(self, *argv):
        with patch("sys.argv", ["ChessTournament.py", *argv]):
            ChessTournament.main()

    def test_unknown_tournament_directory_exits(self):
        with self.assertRaises(SystemExit):
            self._run("--tournament", "does_not_exist", "--command", "init")

    def test_init_then_round_via_argv(self):
        self._run("--tournament", "steinitz_memorial", "--command", "init")
        self.assertTrue((self.tournament_dir / "round_1_pairings.csv").exists())

        pairings = read_csv_rows(self.tournament_dir / "round_1_pairings.csv", Pairing)
        write_pairings_csv(self.tournament_dir, 1, [(p.player1, p.player2, "1") for p in pairings])

        self._run("--tournament", "steinitz_memorial", "--command", "round", "--round", "1")
        self.assertTrue((self.tournament_dir / "round_1_standings.csv").exists())

    def test_value_error_surfaces_as_system_exit_with_message(self):
        self._run("--tournament", "steinitz_memorial", "--command", "init")
        pairings = read_csv_rows(self.tournament_dir / "round_1_pairings.csv", Pairing)
        write_pairings_csv(self.tournament_dir, 1, [(p.player1, p.player2, "9") for p in pairings])

        with self.assertRaises(SystemExit) as ctx:
            self._run("--tournament", "steinitz_memorial", "--command", "round", "--round", "1")
        self.assertIn("Error:", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
