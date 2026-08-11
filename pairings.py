from model.pairing import Pairing

BYE = "BYE"


def generate_round1_pairings(players):
    names = [p.name for p in players]
    if len(names) % 2:
        names.append(BYE)
    n = len(names)
    return [Pairing(names[i], names[n - 1 - i]) for i in range(n // 2)]
