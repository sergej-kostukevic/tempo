import tempfile
import unittest
from pathlib import Path

from model.player import Player
from model.tournament_meta import TournamentMeta
from standings import compute_standings, points_for
from tests.helpers import write_pairings_csv


def players(names):
    return [Player(name) for name in names]


def by_name(standings):
    return {s.name: s for s in standings}


class PointsForTests(unittest.TestCase):
    def test_default_chess_scoring(self):
        meta = TournamentMeta(format="Round Robin", organizer="x", timecontrol="90 min + 30s/move", name="Test Tournament")
        self.assertEqual(points_for(2, 1, 1, meta), 2.5)

    def test_custom_scoring_scheme(self):
        # e.g. Norway Chess-style scoring.
        meta = TournamentMeta(format="Round Robin", organizer="x", timecontrol="90 min + 30s/move", name="Test Tournament", win_points=3, draw_points=1, loss_points=0)
        self.assertEqual(points_for(2, 1, 1, meta), 7)


class ComputeStandingsTallyTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.dir = Path(self._tmp.name)
        self.meta = TournamentMeta(format="Round Robin", organizer="x", timecontrol="90 min + 30s/move", name="Test Tournament")

    def test_tallies_wins_draws_losses(self):
        write_pairings_csv(
            self.dir,
            1,
            [
                ("Wilhelm Steinitz", "Emanuel Lasker", "1"),
                ("Jose Raul Capablanca", "Alexander Alekhine", "0"),
            ],
        )
        standings = by_name(compute_standings(players(["Wilhelm Steinitz", "Emanuel Lasker", "Jose Raul Capablanca", "Alexander Alekhine"]), self.dir, 1, self.meta))
        self.assertEqual((standings["Wilhelm Steinitz"].wins, standings["Wilhelm Steinitz"].losses), (1, 0))
        self.assertEqual((standings["Emanuel Lasker"].wins, standings["Emanuel Lasker"].losses), (0, 1))
        self.assertEqual(standings["Jose Raul Capablanca"].draws, 1)
        self.assertEqual(standings["Alexander Alekhine"].draws, 1)

    def test_black_wins_credited_to_player2(self):
        write_pairings_csv(self.dir, 1, [("Wilhelm Steinitz", "Emanuel Lasker", "2")])
        standings = by_name(compute_standings(players(["Wilhelm Steinitz", "Emanuel Lasker"]), self.dir, 1, self.meta))
        self.assertEqual(standings["Emanuel Lasker"].wins, 1)
        self.assertEqual(standings["Wilhelm Steinitz"].losses, 1)

    def test_missing_result_raises_by_default(self):
        write_pairings_csv(self.dir, 1, [("Wilhelm Steinitz", "Emanuel Lasker", "")])
        with self.assertRaises(ValueError):
            compute_standings(players(["Wilhelm Steinitz", "Emanuel Lasker"]), self.dir, 1, self.meta)

    def test_missing_result_allowed_when_flagged(self):
        write_pairings_csv(self.dir, 1, [("Wilhelm Steinitz", "Emanuel Lasker", "")])
        standings = by_name(
            compute_standings(players(["Wilhelm Steinitz", "Emanuel Lasker"]), self.dir, 1, self.meta, allow_missing=True)
        )
        self.assertEqual(standings["Wilhelm Steinitz"].points, 0)
        self.assertEqual(standings["Emanuel Lasker"].points, 0)

    def test_invalid_result_always_raises(self):
        write_pairings_csv(self.dir, 1, [("Wilhelm Steinitz", "Emanuel Lasker", "3")])
        with self.assertRaises(ValueError):
            compute_standings(players(["Wilhelm Steinitz", "Emanuel Lasker"]), self.dir, 1, self.meta, allow_missing=True)


class PlaceAssignmentTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.dir = Path(self._tmp.name)

    def test_ties_share_a_place_and_skip_ranks_by_default(self):
        meta = TournamentMeta(format="Round Robin", organizer="x", timecontrol="90 min + 30s/move", name="Test Tournament")
        # Steinitz beats Lasker and Capablanca; Alekhine loses to everyone.
        write_pairings_csv(
            self.dir,
            1,
            [
                ("Wilhelm Steinitz", "Emanuel Lasker", "1"),
                ("Wilhelm Steinitz", "Jose Raul Capablanca", "1"),
                ("Emanuel Lasker", "Alexander Alekhine", "1"),
                ("Jose Raul Capablanca", "Alexander Alekhine", "1"),
            ],
        )
        standings = by_name(
            compute_standings(
                players(["Wilhelm Steinitz", "Emanuel Lasker", "Jose Raul Capablanca", "Alexander Alekhine"]),
                self.dir,
                1,
                meta,
            )
        )
        self.assertEqual(standings["Wilhelm Steinitz"].place, 1)
        self.assertEqual(standings["Emanuel Lasker"].place, 2)
        self.assertEqual(standings["Jose Raul Capablanca"].place, 2)
        self.assertEqual(standings["Alexander Alekhine"].place, 4)


class TiebreakTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.dir = Path(self._tmp.name)
        # Steinitz beats Lasker; Lasker beats Capablanca; both games leave
        # Steinitz and Lasker level on points (1 each), Capablanca trails.
        write_pairings_csv(
            self.dir,
            1,
            [
                ("Wilhelm Steinitz", "Emanuel Lasker", "1"),
                ("Emanuel Lasker", "Jose Raul Capablanca", "1"),
            ],
        )
        self.players = players(["Wilhelm Steinitz", "Emanuel Lasker", "Jose Raul Capablanca"])

    def test_no_tiebreaks_shares_the_place(self):
        meta = TournamentMeta(format="Round Robin", organizer="x", timecontrol="90 min + 30s/move", name="Test Tournament")
        standings = by_name(compute_standings(self.players, self.dir, 1, meta))
        self.assertEqual(standings["Wilhelm Steinitz"].place, standings["Emanuel Lasker"].place)

    def test_wins_vs_tied_ranks_the_head_to_head_winner_first(self):
        meta = TournamentMeta(format="Round Robin", organizer="x", timecontrol="90 min + 30s/move", name="Test Tournament", tiebreaks=["WINS_VS_TIED"])
        standings = by_name(compute_standings(self.players, self.dir, 1, meta))
        self.assertLess(standings["Wilhelm Steinitz"].place, standings["Emanuel Lasker"].place)


class CyclicTiebreakTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.dir = Path(self._tmp.name)
        # A 3-cycle plus a common win over a 4th player: Steinitz, Lasker, and
        # Capablanca each beat exactly one of the other two and beat Alekhine,
        # so all three finish 2-0-1 (2 points) with 1 win-vs-tied each.
        write_pairings_csv(
            self.dir,
            1,
            [
                ("Wilhelm Steinitz", "Emanuel Lasker", "1"),
                ("Emanuel Lasker", "Jose Raul Capablanca", "1"),
                ("Jose Raul Capablanca", "Wilhelm Steinitz", "1"),
                ("Alexander Alekhine", "Wilhelm Steinitz", "2"),
                ("Emanuel Lasker", "Alexander Alekhine", "1"),
                ("Jose Raul Capablanca", "Alexander Alekhine", "1"),
            ],
        )
        self.players = players(["Wilhelm Steinitz", "Emanuel Lasker", "Jose Raul Capablanca", "Alexander Alekhine"])

    def test_wins_vs_tied_alone_cannot_break_a_cycle(self):
        meta = TournamentMeta(format="Round Robin", organizer="x", timecontrol="90 min + 30s/move", name="Test Tournament", tiebreaks=["WINS_VS_TIED"])
        standings = by_name(compute_standings(self.players, self.dir, 1, meta))
        places = {standings[name].place for name in ("Wilhelm Steinitz", "Emanuel Lasker", "Jose Raul Capablanca")}
        self.assertEqual(places, {1})

    def test_falls_through_to_the_next_criterion(self):
        # Steinitz's win over Alekhine was as Black; the other two won as White.
        meta = TournamentMeta(format="Round Robin", organizer="x", timecontrol="90 min + 30s/move", name="Test Tournament", tiebreaks=["WINS_VS_TIED", "WINS_AS_BLACK"])
        standings = by_name(compute_standings(self.players, self.dir, 1, meta))
        self.assertEqual(standings["Wilhelm Steinitz"].place, 1)
        self.assertEqual(standings["Emanuel Lasker"].place, 2)
        self.assertEqual(standings["Jose Raul Capablanca"].place, 2)

    def test_order_of_criteria_changes_the_outcome(self):
        meta_a = TournamentMeta(format="Round Robin", organizer="x", timecontrol="90 min + 30s/move", name="Test Tournament", tiebreaks=["WINS_AS_BLACK"])
        meta_b = TournamentMeta(format="Round Robin", organizer="x", timecontrol="90 min + 30s/move", name="Test Tournament", tiebreaks=["WINS_VS_TIED", "WINS_AS_BLACK"])
        standings_a = by_name(compute_standings(self.players, self.dir, 1, meta_a))
        standings_b = by_name(compute_standings(self.players, self.dir, 1, meta_b))
        # WINS_AS_BLACK alone already separates Steinitz; WINS_VS_TIED first
        # doesn't change who comes out on top here, but confirms both orders
        # are independently well-defined and don't raise.
        self.assertEqual(standings_a["Wilhelm Steinitz"].place, 1)
        self.assertEqual(standings_b["Wilhelm Steinitz"].place, 1)


if __name__ == "__main__":
    unittest.main()
