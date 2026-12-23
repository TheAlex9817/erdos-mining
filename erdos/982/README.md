# Erdős #982 (distinct distances from one vertex of a convex polygon): exact finite search

**Verdict, 2026-12-23. PARTIAL.** Exact, exhaustive computation over all convex
`n`-gons with integer vertices in small boxes: no counterexample to Erdős's
conjecture was found, and the only lattice polygons found attaining the
conjectured bound `floor(n/2)` are for `n = 4` and `n = 8`. This is a finite
statement about lattice polygons in bounded boxes; it neither proves nor
disproves the conjecture.

## The problem

[erdosproblems.com/982](https://www.erdosproblems.com/982), verbatim:

> If $n$ distinct points in $\mathbb{R}^2$ form a convex polygon then some
> vertex has at least $\lfloor \frac{n}{2}\rfloor$ different distances to
> other vertices.

The regular polygon shows that `floor(n/2)` cannot be raised. With `R(x)` the
number of distinct distances from `x`, Fishburn conjectures `sum_x R(x) >= C(n,2)`;
Erdős's stronger conjecture (a vertex such that no three vertices are equally
distant from it) is false, see problem #97.

**Exact statement checked** (the Formal Conjectures form,
`FormalConjectures/ErdosProblems/982.lean`, `Erdos982.erdos_982`):

> `∀ n ≥ 3, ∀ p : Fin n → R², Injective p → IsConvexPolygon p →`
> `∃ i, #{ d : ℝ | ∃ j ≠ i, d = dist (p i) (p j) } ≥ n / 2`

i.e. for `n ≥ 3` distinct points in convex position, some vertex has at least
`⌊n/2⌋` distinct distances to the other vertices. Here `IsConvexPolygon` is
EuclideanGeometry's predicate: for every `i < j < k` the oriented angle at `p j`
has the same sign, all positive or all negative; three collinear points are
excluded because the middle one lies in the hull of the other two.

In this repository we compute, for a convex polygon `P` with vertices `p_0..p_{n-1}`,

    M(P) = max over vertices v of #{ distinct squared distances |v - w|², w != v }.

The conjecture is `M(P) ≥ floor(n/2)` for every convex `n`-gon.

## Prior work

From [erdosproblems.com/982](https://www.erdosproblems.com/982) and
[erdosproblemaday.com/problem/982](https://erdosproblemaday.com/problem/982)
(read 2026-12-23):

- Erdős [Er46b] posed it; references [Er75f, p.100], [Er87b, p.175].
- Moser [Mo52]: `f(n) ≥ ⌈n/3⌉`, where `f(n)` is the maximal number of such
  distances guaranteed for every convex `n`-gon.
- Erdős–Fishburn [ErFi94]: `f(n) ≥ ⌊n/3 + 1⌋`.
- Dumitrescu [Du06b]: `f(n) ≥ ⌈(13n − 6)/36⌉`.
- Nivasch–Pach–Pinchasi–Zerbib [NPPZ13], [arXiv:1207.1266](https://arxiv.org/abs/1207.1266):
  `f(n) ≥ (13/36 + 1/22701) n − O(1)`, about `0.361n`, the best published bound.
- Dec 2026, Lean, unrefereed: Doruk Yüksel's proof of
  `f(n) ≥ ⌈1661 n/4000 − 1/2⌉` (about `0.41525n`), release v1.2; the tracker
  rebuilt it and restated it against Formal Conjectures' definition. Also his
  solver proofs of `⌊n/2⌋` for `14 ≤ n ≤ 21` (the tracker verified 14–17).
  [repo](https://github.com/dorukyksl/erdos-982-lean),
  [manuscript](https://github.com/dorukyksl/erdos-982-general-bound).
- Puniru's note (15 Dec 2026) claims `0.41n − 1` for `n ≥ 6` on paper, and a
  working paper in the same repository claims `⌊n/2⌋` for `n > 10^523506016`;
  both unchecked (reported by the tracker).
- A paper [2612.03846](https://hexagonmath.org/2612.03846v1) claims an
  affirmative proof of Fishburn's stronger conjecture; listed as an unchecked
  claim under "Recent developments" at erdosproblems.com/982. We did not check it.
- Two variants are marked solved in Formal Conjectures, with proofs:
  points on a common circle ([Lean](https://github.com/arex1337/formal-conjectures-proofs/blob/3b7d581c75fd00e482deabfb20675cf3ccfaf49f/Erdos982/GeneralCircle.lean))
  and points near a circle ([Palomar](https://palomar-registry.org/entry.html?id=PALOMAR-2026-12-03-000056&version=1)).

We claim no improvement of `f(n)` and no priority: the finite values `n ≤ 21`
and the linear bounds above are prior work.

## Elementary observations (context, not new results)

1. *Concyclic case* (a solved variant, see above): if all vertices lie on one
   circle, then from a vertex `v` every distance class has at most 2 members,
   because two distinct circles meet in at most two points. Hence
   `R(v) ≥ ⌈(n−1)/2⌉ = ⌊n/2⌋` at **every** vertex.
2. Consequently any counterexample to the conjecture must be **non-cyclic**.
3. If a reflection symmetry of the polygon fixes a vertex `v`, then every
   distance class at `v` is a union of orbits of that reflection, each of size
   at most 2, so `R(v) ≥ ⌈(n−1)/2⌉ = ⌊n/2⌋`. (Regular polygons have this at
   every vertex; so do the extremal lattice octagons found below.)
4. In a counterexample with `n ≥ 6`, every vertex has a distance class of size
   at least 3: `n−1` distances in at most `⌊n/2⌋−1` classes, and
   `⌈(n−1)/(⌊n/2⌋−1)⌉ = 3` for `n ≥ 6`.

## What is verified here

All 34 `(n, L)` boxes listed below were enumerated **completely**; every stored
extremal polygon was re-checked by the independent verifier, and 7 boxes were
additionally **re-enumerated in full** by the independent Python implementation
with identical count, minimum, minimizer count, equality count and histogram
(`logs/crosscheck.txt`).

Minimum of `M` over **all** convex `n`-gons with integer vertices in `[0,L]²`
(blank: not run; `*`: the conjectured bound `⌊n/2⌋` is attained):

|      | L=3 | L=4 | L=5 | L=6 | L=7 | L=8 | L=9 |
|------|-----|-----|-----|-----|-----|-----|-----|
| n=3  |     | 2   | 2   | 2   |     |     |     |
| n=4  | 2*  | 2*  | 2*  | 2*  |     |     |     |
| n=5  | 3   | 3   | 3   | 3   |     |     |     |
| n=6  | 4   | 4   | 4   | 4   | 4   | 4   | 4   |
| n=7  | 6   | 5   | 5   | 4   | 4   | 4   |     |
| n=8  | 6   | 6   | 6   | 4*  | 4*  | 4*  |     |
| n=9  |     | 8   | 7   | 7   | 7   |     |     |

Full counts, minimizer counts and wall times: `certificates/summary_table.txt`.

- **No counterexample.** In no box is `M < ⌊n/2⌋`; the exhaustive search found no
  convex lattice polygon violating the conjecture.
- **Equality** `M = ⌊n/2⌋` occurs only for `n = 4` (22, 66, 151, 312 polygons at
  L = 3, 4, 5, 6; each full set re-enumerated and classified: every one is a
  rhombus, squares included) and `n = 8`
  (1 polygon at L = 6, 4 at L = 7, 10 at L = 8; up to translation all of one
  shape). For `n = 6` the minimum stayed 4 (conjectured 3) in every box up to
  L = 9, which holds 103,112,800 convex hexagons; for `n = 5` it stayed 3
  (conjectured 2). These are minima over lattice polygons only, not over all
  polygons.
- `n = 3`: minimum `M = 2` although `⌊3/2⌋ = 1`; the equilateral triangle has no
  integer embedding, so the lattice cannot realize the extremal case.

The extremal octagon (unique at L = 6): vertices
`(3,0),(1,1),(0,3),(1,5),(3,6),(5,5),(6,3),(5,1)`, the union of the two
`D4`-orbits of radius `3` and `2√2` around `(3,3)`. From each vertex the
squared distances split as `5²(×2), 18²(×2), 29²(×2), 36(×1)` (mirror pairs
plus the opposite vertex), so `R(v) = 4` exactly, as observation 3 explains.
The octagon is **not cyclic** (the two orbits have different radii). Details:
`certificates/equality_analysis.txt`.


## Controls

`logs/controls.txt`, produced by `code/controls.sh`:

- known values recomputed by both implementations: square `M = 2`, rhombus
  `M = 2`, `2×1` rectangle `M = 3`, an integer hexagon `M = 4`;
- rejection controls: a square with its centre, a square with an edge
  midpoint, three collinear points, and a duplicated point are all refused by
  the convex-position test;
- concyclic control: an octagon on `x² + y² = 25` has `R(v) ≥ 4` at every
  vertex, as observation 1 predicts;
- direction-aware calibration: a certificate with one `M` value tampered is
  refused, and a certificate with a tampered `count_convex` is refused by the
  independent re-enumeration;
- determinism: two identical runs agree byte for byte except the recorded
  wall time.

## Reproducibility

    bash code/run_all.sh        # build, all runs, verification, cross-checks, controls
    bash code/controls.sh       # controls only

`code/enum_convex.cpp` is the search, `code/verify982.py` the independent
verifier, `code/show_poly.py` prints stored extremal polygons. Per-run wall
time and maximum RSS are in `logs/time_L*_n*.txt`; all file hashes are in
`hashes.txt`. Runs are single-threaded; the whole reproduction is a few minutes
of wall time and a few MB of memory, well inside the 20 min / 4 threads / 2 GB
budget.

## Limits (what is not claimed)

- Only **integer-coordinate** polygons in the boxes enumerated are covered.
  Nothing is claimed about general real-coordinate polygons; the regular
  polygons (the conjectured extremizers) are irrational for `n ≠ 4` and are not
  in the lattice.
- A finite check can refute the conjecture but cannot prove it. No such
  refutation was found in the boxes searched.
- `L=8, n=8` was once killed by a 120 s per-run cap during the timing sweep
  (`logs/timing_sweep.txt`, recorded as incomplete). It was later rerun to
  completion (132 s, `certificates/enum_L8_n8.txt`); no other run was left
  incomplete. All runs are single-threaded, about 12.5 minutes of wall time in
  total including the sweep, with at most 4.2 MB peak RSS
  (`logs/time_L*_n*.txt`), inside the 20 min / 4 threads / 2 GB budget.
- No claim is made about the correctness of any prior proof or claim listed
  above; we did not check them.
