import unittest

from model.pairing import BLACK_WINS, DRAW, Pairing, WHITE_WINS
from model.player import Player
from model.standing import Standing


class PlayerTests(unittest.TestCase):
    def test_note_defaults_empty(self):
        self.assertEqual(Player("Wilhelm Steinitz").note, "")


class PairingTests(unittest.TestCase):
    def test_result_defaults_blank(self):
        self.assertEqual(Pairing("Wilhelm Steinitz", "Emanuel Lasker").result, "")

    def test_result_codes(self):
        self.assertEqual(WHITE_WINS, "1")
        self.assertEqual(BLACK_WINS, "2")
        self.assertEqual(DRAW, "0")


class StandingTests(unittest.TestCase):
    def test_place_defaults_zero(self):
        self.assertEqual(Standing("Wilhelm Steinitz", 1, 0, 0, 1.0).place, 0)


if __name__ == "__main__":
    unittest.main()
