# Exact eight-vertex graph-metric subtour gap

Thomas Bezabeh initiated this project. ChatGPT examined the sources, computed the tour and LP certificates, wrote the independent exact verifier and Lean certificate checks, ran the checks, and prepared this note. The result has no independent human review.

[TheoremDB P2604](https://theoremdb.org/statements/P2604/) asks for the largest ratio of a shortest traveling-salesman tour to the subtour LP value, using shortest-path distances in a connected simple, unweighted graph on eight vertices. A tour visits all vertices and returns to its start. The LP can use fractional connections, but each vertex must have total incident weight two, and every split of the vertices into two nonempty groups must have at least two units of weight across it.

The maximum is **10/9**. Exactly two graph types attain it. One consists of three paths of length three joining the same two endpoints, with no shared interior vertices. The other adds an edge between those endpoints. In both, a shortest tour costs 10 and the fractional optimum costs 9. Their graph6 labels in the supplied corpus are `GCOf?w` and `GCOf?{`.

## Why both examples attain the bound

Both graphs are bipartite, so every closed walk in their original roads has even length. A tour in the distance metric expands to such a walk, so its cost is even. A cost-eight tour would have to use only unit edges. Each of the six interior vertices has only two neighbors in the road graph, so both incident edges at each interior vertex would have to belong to the cycle. This forces three cycle edges at each common endpoint, which is impossible. The tour `0,1,4,3,7,5,2,6,0` costs 10 in the corpus labels and exhibits equality.

The LP certificate assigns weights 1 and 1/2 to eleven edges in the complete distance graph. The exact checker verifies the degree equations, all 254 proper nonempty cuts, and the cost of 9. For the lower bound of 9, the same nine cuts work in both graphs, each with weight 1/2. Their vertex masks are `1,2,4,8,9,16,18,32,36`. Bit i in a mask means vertex i is in that cut.

## Why the sweep certifies the upper bound

For each graph we supply a tour of cost C and nonnegative weights on cuts. For every unordered vertex pair, the total weight of cuts separating the pair is at most its shortest-path distance. Multiplying each LP cut inequality by its weight, adding the resulting inequalities, and using nonnegative LP edge variables gives a lower bound L = twice the sum of the cut weights on the metric subtour LP. Therefore the true ratio is at most C/L. The checker verifies C/L ≤ 10/9 for every row, and strict inequality for every row other than the two attaining graphs. It independently checks both optimal tours by enumerating the 5,040 orders that start at vertex 0.

`sweep.py` discovers the certificates. It computes distances by Floyd–Warshall and sends a road-edge cut LP to SciPy/HiGHS. The search converts suggested cut weights to small rational numbers. The proof of the bound does not need the solver, its tolerances, or the equivalence between the road-edge and metric LPs. `check.py` recomputes distances by breadth-first search, verifies each cut weight against every pair in the complete metric using exact fractions, and checks each tour. Corpus coverage relies on the stated graph enumeration. The McKay corpus and a separate nauty 2.9.3 generation give the same graph types after canonical labeling.

## Lean scope

`Witness.lean` checks the explicit certificates for both attaining graphs. It computes distances by looking for paths of lengths 1, 2 and 3 and checks that all pairs have distance at most 3. It checks primal degrees, every nontrivial cut and the scaled objective, checks the nine dual cuts against every pair, and verifies the displayed tour and its cost. The proof kernel does not check the tour lower-bound argument, the meaning of the LP dual certificates, the graph corpus, or the universal sweep. Those are supported respectively by the argument above and the independent exact verifier. Both Lean theorem axiom reports are in `lean-audit.txt`.

## Reproduce

From the repository root, with Python 3.10+ and the pinned Lean 4.28.0 toolchain:

```sh
python3 check.py
lean -o Witness.olean Witness.lean
```

To regenerate the certificates, use `python3 -m pip install -r requirements.txt` and `python3 sweep.py`, followed by `python3 check.py`. The external solver may choose a different valid dual when optima are tied. To check the corpus with the pinned nauty 2.9.3 version, run the following in Bash with `geng` and `labelg` on PATH:

```bash
geng -cq 8 > generated.g6
labelg -q graph8c.g6 official-canonical.g6
labelg -q generated.g6 generated-canonical.g6
diff -u <(sort official-canonical.g6) <(sort generated-canonical.g6)
```

## Sources and scope

- Brendan D. McKay, [connected eight-vertex graphs](https://users.cecs.anu.edu.au/~bdm/data/graphs.html). The unmodified file `graph8c.g6` is from this collection, licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See also McKay and Piperno, [Practical Graph Isomorphism, II](https://doi.org/10.1016/j.jsc.2013.09.003).
- Benoit and Boyd, [Finding the exact integrality gap for small Traveling Salesman Problems](https://dblp.org/rec/journals/mor/BenoitB08), discuss the three-path family and treat general metric distances. Cook, Hougardy and Petrich, [Extending Exact Integrality Gap Computations for the Metric TSP](https://arxiv.org/abs/2603.12995), verify the small-order results for general metrics. Their eight-vertex gap is 8/7. This note treats the narrower unweighted graph-metric family.
- [TheoremDB P2604](https://theoremdb.org/statements/P2604/) records the graph-metric problem and proposes the finite sweep. Qian, Schalekamp, Williamson and van Zuylen [study distances one and two](https://arxiv.org/abs/1107.1630), another related class. The three-path graph with no shortcut here has distances of three. Priority for the exact graph-metric upper bound and the classification is uncertain.
