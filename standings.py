from model.csv_model import read_csv_rows
from model.pairing import BLACK_WINS, DRAW, Pairing, WHITE_WINS
from model.standing import Standing


def points_for(wins, draws, losses, meta):
    return wins * meta.win_points + draws * meta.draw_points + losses * meta.loss_points


def compute_standings(players, tournament_dir, through_round, meta, allow_missing=False):
    tally = {p.name: {"wins": 0, "draws": 0, "losses": 0} for p in players}
    errors = []

    for round_no in range(1, through_round + 1):
        path = tournament_dir / f"round_{round_no}_pairings.csv"
        for pairing in read_csv_rows(path, Pairing):
            game = f"{path.name}: {pairing.player1} vs {pairing.player2}"
            result = pairing.result
            if not result:
                if not allow_missing:
                    errors.append(f"{game}: missing result")
            elif result == WHITE_WINS:
                tally[pairing.player1]["wins"] += 1
                tally[pairing.player2]["losses"] += 1
            elif result == BLACK_WINS:
                tally[pairing.player2]["wins"] += 1
                tally[pairing.player1]["losses"] += 1
            elif result == DRAW:
                tally[pairing.player1]["draws"] += 1
                tally[pairing.player2]["draws"] += 1
            else:
                errors.append(f"{game}: invalid result {result!r} (expected 1, 2, or 0)")

    if errors:
        raise ValueError("\n".join(errors))

    standings = [
        Standing(name, t["wins"], t["draws"], t["losses"], points_for(**t, meta=meta))
        for name, t in tally.items()
    ]
    standings.sort(key=lambda s: (-s.points, s.name))
    return standings
