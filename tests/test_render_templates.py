import unittest

from model.pairing import Pairing
from model.standing import Standing
from model.tournament_meta import TournamentMeta
from render.templates import (
    MEDALS,
    _place,
    format_result,
    ordinal,
    render_current_standings,
    render_final_standings_from_standings,
    render_pairings,
    render_round_standings,
    render_starting_list,
)


class OrdinalTests(unittest.TestCase):
    def test_common_suffixes(self):
        self.assertEqual(ordinal(1), "1st")
        self.assertEqual(ordinal(2), "2nd")
        self.assertEqual(ordinal(3), "3rd")
        self.assertEqual(ordinal(4), "4th")

    def test_teens_are_always_th(self):
        self.assertEqual(ordinal(11), "11th")
        self.assertEqual(ordinal(12), "12th")
        self.assertEqual(ordinal(13), "13th")

    def test_higher_numbers_follow_the_last_digit(self):
        self.assertEqual(ordinal(21), "21st")
        self.assertEqual(ordinal(22), "22nd")
        self.assertEqual(ordinal(23), "23rd")
        self.assertEqual(ordinal(111), "111th")


class FormatResultTests(unittest.TestCase):
    def test_known_codes(self):
        self.assertEqual(format_result("1"), "1-0")
        self.assertEqual(format_result("2"), "0-1")
        self.assertEqual(format_result("0"), "½-½")

    def test_blank_result_passes_through(self):
        self.assertEqual(format_result(""), "")


class PlaceLabelTests(unittest.TestCase):
    def test_without_medals_is_plain_ordinal(self):
        self.assertEqual(_place(1, show_medals=False), "1st")

    def test_with_medals_top_three(self):
        self.assertEqual(_place(1, show_medals=True), f"{MEDALS[0]} 1st")
        self.assertEqual(_place(2, show_medals=True), f"{MEDALS[1]} 2nd")
        self.assertEqual(_place(3, show_medals=True), f"{MEDALS[2]} 3rd")

    def test_with_medals_beyond_top_three_has_no_medal(self):
        self.assertEqual(_place(4, show_medals=True), "   4th")


class RenderStartingListTests(unittest.TestCase):
    def test_includes_players_and_notes(self):
        from model.player import Player

        meta = TournamentMeta(format="Round Robin", organizer="Test Committee", timecontrol="90 min + 30s/move", name="Test Tournament")
        table = render_starting_list(meta, [Player("Wilhelm Steinitz", "Vienna"), Player("Emanuel Lasker")])
        self.assertIn("Wilhelm Steinitz", table)
        self.assertIn("Vienna", table)
        self.assertIn("Emanuel Lasker", table)
        self.assertIn("STARTING LIST", table)


class RenderPairingsTests(unittest.TestCase):
    def test_shows_players_and_notation_result(self):
        meta = TournamentMeta(format="Round Robin", organizer="Test Committee", timecontrol="90 min + 30s/move", name="Test Tournament")
        pairings = [Pairing("Wilhelm Steinitz", "Emanuel Lasker", "1")]
        table = render_pairings(meta, 1, pairings, 2)
        self.assertIn("ROUND 1 PAIRINGS", table)
        self.assertIn("Wilhelm Steinitz", table)
        self.assertIn("Emanuel Lasker", table)
        self.assertIn("1-0", table)


class RankingPageTests(unittest.TestCase):
    def setUp(self):
        self.meta = TournamentMeta(format="Round Robin", organizer="Test Committee", timecontrol="90 min + 30s/move", name="Test Tournament")
        self.standings = [
            Standing("Wilhelm Steinitz", 1, 0, 0, 1.0, place=1),
            Standing("Emanuel Lasker", 0, 1, 0, 0.5, place=2),
            Standing("Jose Raul Capablanca", 0, 1, 0, 0.5, place=2),
        ]

    def test_tied_rows_share_a_blank_place_cell(self):
        table = render_round_standings(self.meta, 1, self.standings)
        lasker_line = next(line for line in table.splitlines() if "Lasker" in line)
        capablanca_line = next(line for line in table.splitlines() if "Capablanca" in line)
        self.assertEqual(lasker_line.split("|")[1].strip(), "2nd")
        self.assertEqual(capablanca_line.split("|")[1].strip(), "")

    def test_round_and_current_standings_have_no_medals(self):
        round_table = render_round_standings(self.meta, 1, self.standings)
        current_table = render_current_standings(self.meta, self.standings)
        for medal in MEDALS:
            self.assertNotIn(medal, round_table)
            self.assertNotIn(medal, current_table)

    def test_final_standings_show_a_medal_for_first_place(self):
        table = render_final_standings_from_standings(self.meta, self.standings)
        self.assertIn(MEDALS[0], table)
        self.assertIn("FINAL STANDINGS", table)


if __name__ == "__main__":
    unittest.main()
