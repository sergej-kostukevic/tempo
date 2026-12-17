import dataclasses

from layout import pairings_path
from model.csv_model import read_csv_rows
from model.pairing import BLACK_WINS, DRAW, Pairing, WHITE_WINS
from model.standing import Standing


def points_for(wins, draws, losses, meta):
    return wins * meta.win_points + draws * meta.draw_points + losses * meta.loss_points


def _tiebreak_score(criterion, standing, group, wins_as_black, head_to_head_wins):
    if criterion == "WINS":
        return standing.wins
    if criterion == "WINS_AS_BLACK":
        return wins_as_black[standing.name]
    # WINS_VS_TIED: wins against the other players in this same tied group.
    return sum(head_to_head_wins[standing.name].get(other.name, 0) for other in group if other.name != standing.name)


def _rank_groups(group, tiebreaks, wins_as_black, head_to_head_wins):
    # Recursively splits a group of players tied so far by applying
    # tiebreaks in order; returns a flat, ordered list of leaf groups, each
    # one a set of players that remains tied after every tiebreak was tried.
    if len(group) <= 1 or not tiebreaks:
        return [sorted(group, key=lambda s: s.name)]

    criterion, *rest = tiebreaks
    buckets = {}
    for standing in group:
        score = _tiebreak_score(criterion, standing, group, wins_as_black, head_to_head_wins)
        buckets.setdefault(score, []).append(standing)

    leaves = []
    for score in sorted(buckets, reverse=True):
        leaves.extend(_rank_groups(buckets[score], rest, wins_as_black, head_to_head_wins))
    return leaves


def compute_standings(players, tournament_dir, through_round, meta, allow_missing=False):
    tally = {p.name: {"wins": 0, "draws": 0, "losses": 0} for p in players}
    wins_as_black = {p.name: 0 for p in players}
    head_to_head_wins = {p.name: {} for p in players}
    errors = []

    for round_no in range(1, through_round + 1):
        path = pairings_path(tournament_dir, round_no)
        for pairing in read_csv_rows(path, Pairing):
            game = f"{path.name}: {pairing.player1} vs {pairing.player2}"
            result = pairing.result
            if not result:
                if not allow_missing:
                    errors.append(f"{game}: missing result")
            elif result == WHITE_WINS:
                tally[pairing.player1]["wins"] += 1
                tally[pairing.player2]["losses"] += 1
                head_to_head_wins[pairing.player1][pairing.player2] = (
                    head_to_head_wins[pairing.player1].get(pairing.player2, 0) + 1
                )
            elif result == BLACK_WINS:
                tally[pairing.player2]["wins"] += 1
                tally[pairing.player1]["losses"] += 1
                wins_as_black[pairing.player2] += 1
                head_to_head_wins[pairing.player2][pairing.player1] = (
                    head_to_head_wins[pairing.player2].get(pairing.player1, 0) + 1
                )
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

    points_groups = {}
    for standing in standings:
        points_groups.setdefault(standing.points, []).append(standing)

    leaves = []
    for points in sorted(points_groups, reverse=True):
        leaves.extend(_rank_groups(points_groups[points], meta.tiebreaks, wins_as_black, head_to_head_wins))

    ordered = []
    place = 1
    for leaf in leaves:
        ordered.extend(dataclasses.replace(standing, place=place) for standing in leaf)
        place += len(leaf)
    return ordered
