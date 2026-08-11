from model.csv_model import read_csv_rows
from model.pairing import Pairing
from model.standing import Standing

WHITE_WINS = "1"
BLACK_WINS = "2"
DRAW = "0"


def points_for(wins, draws, losses, meta):
    return wins * meta.win_points + draws * meta.draw_points + losses * meta.loss_points


def compute_standings(players, tournament_dir, through_round, meta):
    tally = {p.name: {"wins": 0, "draws": 0, "losses": 0} for p in players}

    for round_no in range(1, through_round + 1):
        path = tournament_dir / f"round_{round_no}_pairings.csv"
        for pairing in read_csv_rows(path, Pairing):
            result = pairing.result
            if not result:
                raise ValueError(
                    f"{path}: missing result for {pairing.player1} vs {pairing.player2}"
                )
            if result == WHITE_WINS:
                tally[pairing.player1]["wins"] += 1
                tally[pairing.player2]["losses"] += 1
            elif result == BLACK_WINS:
                tally[pairing.player2]["wins"] += 1
                tally[pairing.player1]["losses"] += 1
            elif result == DRAW:
                tally[pairing.player1]["draws"] += 1
                tally[pairing.player2]["draws"] += 1
            else:
                raise ValueError(
                    f"{path}: unknown result {result!r} for {pairing.player1} vs {pairing.player2}"
                )

    standings = [
        Standing(name, t["wins"], t["draws"], t["losses"], points_for(**t, meta=meta))
        for name, t in tally.items()
    ]
    standings.sort(key=lambda s: (-s.points, s.name))
    return standings
