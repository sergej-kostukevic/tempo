from model.pairing import Pairing

# Internal placeholder for the empty seat in a round-robin schedule when
# there's an odd number of players; never appears in generated output. BYE
# handling for the Swiss format is separate and not implemented yet.
_BYE = None


def _seats(players, round_no):
    names = [p.name for p in players]
    if len(names) % 2:
        names.append(_BYE)
    fixed, rest = names[0], names[1:]
    k = (round_no - 1) % len(rest)
    rotated_rest = rest[k:] + rest[:k]
    return [fixed] + rotated_rest


def total_rounds(player_count):
    # An odd count needs one extra round so everyone's single bye lands somewhere.
    return player_count if player_count % 2 else player_count - 1


def generate_pairings(players, round_no):
    seats = _seats(players, round_no)
    n = len(seats)
    pairings = []
    for i in range(n // 2):
        player1, player2 = seats[i], seats[n - 1 - i]
        if _BYE in (player1, player2):
            continue
        pairings.append(Pairing(player1, player2))
    return pairings
