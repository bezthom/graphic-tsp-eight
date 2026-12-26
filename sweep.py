"""Discover exact upper-bound certificates for TheoremDB P2604."""
import json
from fractions import Fraction
from itertools import permutations
from pathlib import Path

import numpy as np
from scipy.optimize import linprog

N = 8
EDGES = [(u, v) for v in range(N) for u in range(v)]
MASKS = range(1, 128)
CUTS = np.array([[(mask >> u ^ mask >> v) & 1 for u, v in EDGES]
                 for mask in MASKS])
ORDERS = np.array([(0, *o, 0) for o in permutations(range(1, N)) if o[0] < o[-1]])


def decode(g):
    bits = ''.join(f'{ord(c) - 63:06b}' for c in g[1:])
    return [i for i in range(len(EDGES)) if bits[i] == '1']


def evaluate(g):
    active = decode(g)
    d = np.full((N, N), N, dtype=int)
    np.fill_diagonal(d, 0)
    for i in active:
        u, v = EDGES[i]
        d[u, v] = d[v, u] = 1
    for k in range(N):
        d = np.minimum(d, d[:, k, None] + d[None, k, :])
    assert np.max(d) < N
    costs = d[ORDERS[:, :-1], ORDERS[:, 1:]].sum(axis=1)
    j = costs.argmin()
    tour = ORDERS[j, :-1].tolist()
    cost = int(costs[j])
    if cost == N:
        y = [(min(1 << v, 255 ^ (1 << v)), Fraction(1, 2)) for v in range(N)]
    else:
        lp = linprog(np.ones(len(active)), A_ub=-CUTS[:, active],
                     b_ub=np.full(len(CUTS), -2), method='highs')
        if not lp.success:
            raise RuntimeError(lp.message)
        y = [(m, Fraction(float(-x)).limit_denominator(10000))
             for m, x in zip(MASKS, lp.ineqlin.marginals) if x != 0]
    bound = 2 * sum(w for _, w in y)
    return Fraction(cost, bound), [g, tour, [[m,w.numerator,w.denominator] for m,w in y]]


def main():
    cases = Path('graph8c.g6').read_text().splitlines()
    maximum = Fraction(0)
    with Path('certificates.jsonl').open('w') as dest:
        for g in cases:
            ratio, certificate = evaluate(g)
            if ratio > maximum:
                maximum = ratio
                print(g, maximum, certificate, flush=True)
            dest.write(json.dumps(certificate, separators=(',', ':')) + '\n')
    print('Maximum candidate:', maximum, 'over', len(cases), 'graphs')


if __name__ == '__main__':
    main()
