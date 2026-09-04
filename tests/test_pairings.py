import unittest
from itertools import combinations

from model.player import Player
from pairings import _color_orientation, _round_matchups, generate_pairings, total_rounds
from tests.helpers import CHAMPIONS


def players(names):
    return [Player(name) for name in names]


class TotalRoundsTests(unittest.TestCase):
    def test_odd_player_count_needs_n_rounds(self):
        self.assertEqual(total_rounds(5), 5)
        self.assertEqual(total_rounds(3), 3)

    def test_even_player_count_needs_n_minus_1_rounds(self):
        self.assertEqual(total_rounds(4), 3)
        self.assertEqual(total_rounds(6), 5)


class ScheduleCoverageTests(unittest.TestCase):
    def _all_pairings(self, names):
        ps = players(names)
        rounds = total_rounds(len(ps))
        pairings = []
        for round_no in range(1, rounds + 1):
            pairings.extend(generate_pairings(ps, round_no))
        return pairings

    def _assert_full_round_robin(self, names):
        expected = {frozenset(pair) for pair in combinations(names, 2)}
        actual = {frozenset((p.player1, p.player2)) for p in self._all_pairings(names)}
        self.assertEqual(actual, expected)

    def test_full_coverage_odd_player_count(self):
        self._assert_full_round_robin(CHAMPIONS[:5])

    def test_full_coverage_even_player_count(self):
        self._assert_full_round_robin(CHAMPIONS[:4])

    def test_no_duplicate_pairings_across_rounds(self):
        pairs = [frozenset((p.player1, p.player2)) for p in self._all_pairings(CHAMPIONS[:6])]
        self.assertEqual(len(pairs), len(set(pairs)))


class ByeTests(unittest.TestCase):
    def test_odd_player_count_gives_everyone_exactly_one_bye(self):
        names = CHAMPIONS[:5]
        ps = players(names)
        byes = {name: 0 for name in names}
        for round_no in range(1, total_rounds(len(ps)) + 1):
            playing = {name for pairing in _round_matchups(ps, round_no) for name in pairing}
            for name in names:
                if name not in playing:
                    byes[name] += 1
        self.assertEqual(byes, {name: 1 for name in names})

    def test_even_player_count_has_no_byes(self):
        names = CHAMPIONS[:4]
        ps = players(names)
        for round_no in range(1, total_rounds(len(ps)) + 1):
            self.assertEqual(len(_round_matchups(ps, round_no)), len(names) // 2)


class ColorBalanceTests(unittest.TestCase):
    def _white_black_counts(self, names):
        ps = players(names)
        white = {name: 0 for name in names}
        black = {name: 0 for name in names}
        for round_no in range(1, total_rounds(len(ps)) + 1):
            for pairing in generate_pairings(ps, round_no):
                white[pairing.player1] += 1
                black[pairing.player2] += 1
        return white, black

    def test_odd_player_count_splits_exactly_even(self):
        names = CHAMPIONS[:5]
        white, black = self._white_black_counts(names)
        for name in names:
            self.assertEqual(white[name], black[name], msg=name)

    def test_even_player_count_splits_as_close_as_possible(self):
        names = CHAMPIONS[:4]
        white, black = self._white_black_counts(names)
        for name in names:
            # n-1 games is odd for an even player count, so a perfect split is
            # impossible; the best achievable is off by exactly one.
            self.assertEqual(abs(white[name] - black[name]), 1, msg=name)

    def test_color_orientation_is_deterministic_for_the_same_players(self):
        ps = players(CHAMPIONS[:6])
        self.assertEqual(_color_orientation(ps), _color_orientation(ps))


if __name__ == "__main__":
    unittest.main()
