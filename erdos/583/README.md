# Erdős #583: path partitions of connected graphs

**Verdict: PARTIAL.** An exact, exhaustive verification for every connected
simple graph on at most 8 vertices, plus independently verified upper bounds
for a documented subset of the 9-vertex graphs. It is **not** a proof of the
conjecture: exhausting finitely many graphs can never prove a statement for
all n.

## The problem

[erdosproblems.com/583](https://www.erdosproblems.com/583), verbatim:

> Every connected graph on $n$ vertices can be partitioned into at most
> $\lceil n/2\rceil$ edge-disjoint paths.

A problem of Erdős and Gallai. Here a *path* is a subgraph traced out by a
walk with no repeated vertices (a simple path); the paths must be
edge-disjoint and cover every edge. Write μ(G) for the minimum number of
simple paths in such a partition (the *path number* of G).

Known results listed on the page: Lovász [Lo68] proved ⌊n/2⌋ paths **and
cycles** suffice, hence at most n−1 paths; Chung [Ch78] ⌈n/2⌉ trees; Pyber
[Py96] n/2 + O(n^(3/4)) paths; Bonamy–Perrett [BoPe19] the conjecture for
Δ ≤ 5; Blanché–Bonamy–Bonichon [BBB21] for planar graphs; Anto–Basavaraju
[AnBa23] for 2-degenerate graphs; Chu–Fan–Zhou [CFZ26] when the even-degree
induced subgraph is K_m, m ≤ 15; Dean–Kouider [DeKo00] ⌈2n/3⌉ paths for all
graphs, connected or not. Hajós conjectured ⌊n/2⌋ cycles for all-even
graphs.

The only prior computational record found is the working report
[erdosproblemaday.com/report/583](https://erdosproblemaday.com/report/583)
(2026-07-28): exact path numbers for all connected graphs through **n = 8**,
the odd-semi-clique classification there, and an audit of a blog claim
through n = 11. Our n ≤ 8 distribution agrees with it graph by graph, and we
add an independent verification chain; n = 9 was attempted here but is only
partially complete (see below).

## What is established here

1. **Exhaustive exact values, n ≤ 8 (COMPLETE).** Every connected simple
   graph on n ≤ 8 vertices (12,113 isomorphism classes) has its exact path
   number computed, and μ(G) ≤ ⌈n/2⌉ always. The maximum is exactly ⌈n/2⌉,
   attained by K_n (a simple path has at most n−1 edges, so K_n needs
   ⌈n/2⌉ paths).

2. **n = 9 (PARTIAL).** 72,953 of the 261,080 connected 9-vertex classes
   (27.9%) have an explicit decomposition into at most 5 = ⌈9/2⌉ simple
   paths, each checked by the independent verifier; no counterexample was
   found. Exact μ is verified for 56,550 classes (distribution below, max
   5). The remaining 188,127 classes were not reached before the run was
   stopped for budget; the exact-μ computation for 9-vertex graphs is much
   heavier than n = 8 and its dense tail is slow.

3. **n = 10: not claimed.** An 11.7M-class scan was started and stopped;
   nothing at n = 10 is asserted.

4. **Odd semi-clique classification, n ≤ 8 (COMPLETE).** An *odd semi-clique*
   on n = 2k+1 vertices is K_n minus at most k−1 edges, i.e. m > k(n−1); it
   needs ⌈n/2⌉ = k+1 paths because a path has at most n−1 edges. For
   connected graphs with n ≤ 8, μ(G) > ⌊n/2⌋ **iff** G is an odd semi-clique;
   exactly 7 classes (K3, two on 5 vertices, four on 7 vertices). At n = 9 the
   five exact-μ = 5 graphs found so far are consistent with this (all are
   dense), but the classification at n = 9 is not complete.

5. **Disconnected graphs (bonus, n ≤ 9).** μ is additive over components, so
   the exact data give max over **all** n-vertex graphs of μ = ⌊2n/3⌋,
   matching the Dean–Kouider ⌈2n/3⌉ bound; attained by disjoint triangles
   (plus K_2 or an isolated vertex when 3 ∤ n). Directly confirmed on all
   13,598 graphs with n ≤ 8.

## Exact distribution of μ (connected simple graphs)

```
 n  classes  mu=0  mu=1  mu=2  mu=3  mu=4  mu=5   max  ceil(n/2)  status
 1        1     1                                0       1       complete
 2        1            1                         1       1       complete
 3        2            1     1                   2       2       complete
 4        6            1     5                   2       2       complete
 5       21            1    18     2             3       3       complete
 6      112            1    64    47             3       3       complete
 7      853            1   282   566     4       4       4       complete
 8    11117            1  1424  8408  1284       4       4       complete
 9   261080    (partial: 56550 solved exactly) 2996/39117/14432/5   5  5   partial
```

At n = 9 the 56,550 exact values are {μ=2: 2996, μ=3: 39117, μ=4: 14432,
μ=5: 5}; the union with the separate upper-bound scan covers 72,953 classes.

## Method

**Enumeration.** `geng -cq n` (nauty 2.9.3) generates connected graphs up to
isomorphism; counts are checked against OEIS A001349
(1,1,2,6,21,112,853,11117,261080) and the labeled count Σ n!/|Aut(G)|
computed with `countg --a` against OEIS A001187 for every n ≤ 9.

**Exact solver** (`code/pathnum.c`, C). Iterative deepening on the number k
of paths with a complete exact-cover search: a state is a mask U of
uncovered edges plus a budget r; branch on the lowest edge e of U and
enumerate every simple path P ⊆ U containing e exactly once (u-side path A,
v-side path B, P = reverse(A)+e+B); recurse on (U∖P, r−1). This is exhaustive
because in any partition exactly one path contains e. Pruning: per-component
max(1, o/2, ⌈m/(v−1)⌉), failed-state memoisation with exact keys, direct
decision for r = 1.

**Independent certificate verifier** (`code/verify.py`, Python). Reparses
graph6 from scratch and checks every path list: each part is a simple path of
G, parts are edge-disjoint, and they cover E(G) exactly. It shares no code
with the solver.

**Independent optimality proofs.** When μ equals the elementary bound
max(o/2, ⌈Δ/2⌉, ⌈m/(n−1)⌉, 2 if Eulerian) optimality is a proof. Otherwise
the CNF "E(G) splits into at most μ−1 simple paths" is refuted by CaDiCaL
3.1.1 and its DRAT refutation is checked by drat-trim; the same encoder is
then run at k = μ, where it must be SAT, and the model is decoded and
directly checked as a path partition. At n ≤ 8 this covers 196 of the 204
graphs whose μ exceeds the elementary bound; 8 (all n = 8) remain
solver-only: `GEv]~w GEv]|{ GEv~u{ GQzn^[ GUz]}{ GTm~vw GTm~vs GTm|~w`.

**Controls** (`code/control.py`, all PASS): enumeration counts (above);
every tree on n ≤ 9 has μ = #odd/2 (a theorem); μ(K_n) = ⌈n/2⌉,
μ(K_{1,k}) = ⌈k/2⌉, μ(C_n) = 2; a third exact method (brute force over set
partitions of E into paths) agrees on all connected graphs n ≤ 4 and K_5;
negative controls show the verifier rejects tampered certificates; the
n ≤ 8 distribution agrees with the prior working report.

## Limits

- Finite range only: evidence for the conjecture, never a proof.
- n = 9 is partial (27.9% of classes with verified certificates, 21.7% with
  exact μ); a counterexample at n = 9 outside the covered classes is not
  excluded.
- n = 10 is not claimed.
- Enumeration completeness rests on nauty `geng`, cross-checked by two
  independent counts.
- 8 graphs at n = 8 have solver-only lower bounds (listed above).

## Reproduction

```
cd erdos/583
gcc -O3 -march=native -o code/pathnum code/pathnum.c
for n in 1 2 3 4 5 6 7 8 9; do geng -cq $n > data/connected_n$n.g6; done
for n in 1 2 3 4 5 6 7 8; do code/pathnum --nocert < data/connected_n$n.g6 > logs/n${n}_exact.txt; done
for n in 1 2 3 4 5 6 7 8; do code/pathnum < data/connected_n$n.g6; done | python3 code/verify.py --require-bound
python3 code/analyze.py
python3 code/control.py
cat logs/n{6,7,8}_gap.txt | python3 code/sat_exact.py --jobs 16
```

(The n = 9 partial logs were produced by the same commands on the 9-vertex
list with the run stopped early; chunk outputs are concatenated in geng
order, so results are deterministic.)

## Files

```
README.md, body.txt, links.txt, hashes.txt
code/pathnum.c        exact C solver
code/verify.py        independent graph6 parser + certificate verifier
code/sat_exact.py     SAT encoding, CaDiCaL + drat-trim lower-bound proofs
code/control.py       enumeration counts, analytic identities, brute force, negative controls
code/analyze.py       distribution/extremal summaries and consistency checks
code/scan_bound.sh    n = 10 streaming scan (not completed; not claimed)
logs/                 exact tables, gap lists, SAT summaries, partial n = 9 logs
certificates/         extremal graphs for n <= 8
```
