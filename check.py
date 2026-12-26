"""Verify P2604 certificates without SciPy, NumPy or floating point."""
import hashlib
import json
from collections import Counter, deque
from fractions import Fraction
from itertools import combinations, permutations
from pathlib import Path

N = 8
PAIRS = list(combinations(range(N), 2))
TARGET = Fraction(10, 9)
SOURCE_DIGEST = "0002354f1ab3344a2706626a037ad15367bf23a2163aa68f552c3a169ca9a036"
EXPECTED_TIES = ["GCOf?w", "GCOf?{"]
HALF_WEIGHTS = {(0,1):1, (0,3):2, (1,4):2, (3,4):1, (2,5):2, (0,6):1,
                (1,6):1, (2,6):2, (3,7):1, (4,7):1, (5,7):2}


def check(condition, message):
    if not condition:
        raise ValueError(message)


def graph_distances(label):
    check(len(label) == 6 and label[0] == 'G' and all(63 <= ord(c) <= 126 for c in label),
          f"Invalid graph6 label: {label}")
    packed = 0
    for c in label[1:]:
        packed = packed * 64 + ord(c) - 63
    check(packed % 4 == 0, f"Bad padding: {label}")
    neighbors = [set() for _ in range(N)]
    for u, v in PAIRS:
        idx = v * (v - 1) // 2 + u
        if (packed >> (29 - idx)) & 1:
            neighbors[u].add(v)
            neighbors[v].add(u)
    rows = []
    for u in range(N):
        labels = {u: 0}
        queue = deque([u])
        while queue:
            v = queue.popleft()
            for w in neighbors[v] - labels.keys():
                labels[w] = labels[v] + 1
                queue.append(w)
        check(len(labels) == N, f"Disconnected graph: {label}")
        rows.append([labels[v] for v in range(N)])
    return rows


def tour_cost(d, tour):
    return sum(d[u][v] for u, v in zip(tour, tour[1:] + tour[:1]))


def crosses(s, u, v):
    return bool(s & (1 << u)) != bool(s & (1 << v))


def check_witness(d):
    minimum = min(tour_cost(d, (0, *tail)) for tail in permutations(range(1, N)))
    check(minimum == 10, "Attaining graph has the wrong minimum tour")
    for v in range(N):
        check(sum(w for e, w in HALF_WEIGHTS.items() if v in e) == 4, "Bad degree")
    for s in range(1, 255):
        check(sum(w for (u,v),w in HALF_WEIGHTS.items() if crosses(s,u,v)) >= 4, "Bad cut")
    check(sum(d[u][v]*w for (u,v),w in HALF_WEIGHTS.items()) == 18, "Bad primal cost")


def main():
    corpus = Path('graph8c.g6').read_bytes()
    check(hashlib.sha256(corpus).hexdigest() == SOURCE_DIGEST, "Unrecognized graph corpus")
    labels = corpus.decode('ascii').splitlines()
    check(len(labels) == len(set(labels)) == 11117, "Bad corpus count")
    counts = Counter()
    candidates = []
    for label, line in zip(labels, Path('certificates.jsonl').read_text().splitlines(), strict=True):
        cert_label, tour, cert_weights = json.loads(line)
        check(label == cert_label and sorted(tour) == list(range(N)), "Missing or invalid tour")
        d = graph_distances(label)
        weights = [(s, Fraction(p,q)) for s,p,q in cert_weights]
        check(all(0 < s < 255 and w >= 0 for s,w in weights), "Invalid dual weights")
        for u,v in PAIRS:
            check(sum(w for s,w in weights if crosses(s,u,v)) <= d[u][v],
                  f"Dual infeasible for {label}, pair {(u,v)}")
        lower = 2 * sum(w for _,w in weights)
        check(lower > 0, "Invalid cost lower bound")
        upper = tour_cost(d, tour) / lower
        check(upper <= TARGET, f"Gap exceeds 10/9 for {label}")
        counts[upper] += 1
        if upper == TARGET:
            candidates.append(label)
        if label in EXPECTED_TIES:
            check_witness(d)
            check(lower == 9, "Wrong LP lower bound for attaining graph")
    check(candidates == EXPECTED_TIES, "Unexpected set of maximizers")
    print(f"Checked {sum(counts.values())} graphs with exact arithmetic.")
    print("Graphs whose certificate bound equals 10/9:", candidates)
    print("Both attaining graphs: tour = 10, metric subtour LP = 9.")


if __name__ == '__main__':
    main()
