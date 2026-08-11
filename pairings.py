from model.pairing import Pairing


def generate_round1_pairings(players):
    # An odd player count means one player sits out (Berger tables leave the
    # middle seat empty) -- just one fewer pair, no BYE row. BYE handling is
    # for the Swiss format, not implemented yet.
    names = [p.name for p in players]
    n = len(names)
    return [Pairing(names[i], names[n - 1 - i]) for i in range(n // 2)]
