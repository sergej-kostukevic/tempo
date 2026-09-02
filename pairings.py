from model.pairing import Pairing

# Internal placeholder for the empty seat in a round-robin schedule when
# there's an odd number of players; never appears in generated output. BYE
# handling for the Swiss format is separate and not implemented yet.
_BYE = None


class _Virtual:
    """Sentinel vertex added to _color_orientation's graph to balance parity
    for an even player count; never appears in generated output."""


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


def _round_matchups(players, round_no):
    seats = _seats(players, round_no)
    n = len(seats)
    matchups = []
    for i in range(n // 2):
        player1, player2 = seats[i], seats[n - 1 - i]
        if _BYE in (player1, player2):
            continue
        matchups.append((player1, player2))
    return matchups


def _eulerian_orientation(vertices, edges):
    # Standard iterative Hierholzer's algorithm for an undirected Eulerian
    # circuit: each edge is listed in both endpoints' adjacency, a per-vertex
    # position pointer skips edges already consumed (from either side), and
    # the direction an edge is first consumed in becomes its orientation.
    adjacency = {v: [] for v in vertices}
    for idx, (u, v) in enumerate(edges):
        adjacency[u].append((v, idx))
        adjacency[v].append((u, idx))
    visited = [False] * len(edges)
    orientation = [None] * len(edges)
    position = {v: 0 for v in vertices}

    stack = [vertices[0]]
    while stack:
        v = stack[-1]
        adj = adjacency[v]
        while position[v] < len(adj) and visited[adj[position[v]][1]]:
            position[v] += 1
        if position[v] == len(adj):
            stack.pop()
            continue
        u, idx = adj[position[v]]
        visited[idx] = True
        orientation[idx] = (v, u)
        stack.append(u)
    return orientation


def _color_orientation(players):
    # Every player meets every other exactly once across a single round
    # robin, so the color (White/Black) for a pairing can be chosen for the
    # whole tournament at once, independent of which round it falls in: take
    # the complete graph of all player pairs and orient each edge along an
    # Eulerian circuit. That guarantees, for every player, out-degree
    # (White) and in-degree (Black) differ by at most 1 -- exactly 0 when
    # they play an even number of games (an odd player count, since each
    # plays n-1 games), the best possible otherwise (an even player count,
    # where n-1 games is odd and no player can be perfectly split).
    names = [p.name for p in players]
    n = len(names)
    edges = [(names[i], names[j]) for i in range(n) for j in range(i + 1, n)]
    vertices = list(names)
    if n % 2 == 0:
        # Every vertex has odd degree (n-1); a closed Eulerian circuit needs
        # even degree everywhere, so add a virtual vertex connecting to all
        # of them (raising each real vertex's degree by 1, to n) and drop its
        # edges from the result afterwards.
        virtual = _Virtual()
        vertices = vertices + [virtual]
        edges = edges + [(virtual, name) for name in names]

    orientation = _eulerian_orientation(vertices, edges)
    colors = {}
    for (a, b), directed in zip(edges, orientation):
        if isinstance(a, _Virtual) or isinstance(b, _Virtual):
            continue
        colors[frozenset((a, b))] = directed
    return colors


def generate_pairings(players, round_no):
    # Who plays whom each round is fixed by _seats' rotation; colors come
    # from the tournament-wide balanced orientation, not seat position
    # (which would otherwise give the never-rotating fixed player all White
    # games -- seat position has no bearing on color here).
    colors = _color_orientation(players)
    pairings = []
    for player1, player2 in _round_matchups(players, round_no):
        white, black = colors[frozenset((player1, player2))]
        pairings.append(Pairing(white, black))
    return pairings
