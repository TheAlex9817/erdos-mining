# Erdős #132, n = 9: every 9-point set in the plane has at least two rare distances

## Claim

For a finite set `A` of 9 points in the plane and a distance `d`, let
`m_A(d)` be the number of unordered pairs of `A` at distance `d`.  A class
is **rare** when `1 <= m_A(d) <= 9`.  Claim: **every** 9-point set has at
least two rare classes, i.e. no 9-point set has exactly one.

The diameter is always rare (Hopf–Pannwitz: `m(D) <= n`), so the claim is
that a second rare class is forced.

## Reduction (from ../structural/README.md, Theorem A)

If a set of `n` points has exactly one rare class and `k` distance classes,
then the rare class is the diameter, `k = floor(n/2)` exactly, and (for
`n = 2k+1`) the profile is `(m_D, n+1, ..., n+1)` with `1 <= m_D <= k+2`.
For `n = 9`, `k = 4`, `m_D <= 6`, and the other three classes have at least
`n+1 = 10` pairs.  With `C(9,2) = 36` pairs this leaves exactly the 16
profiles `{a, b, c, m_D}` with `a >= b >= c >= 10`, `1 <= m_D <= 6` and
`a+b+c+m_D = 36` (`profiles_n9.py`).

## Method: diameter-anchored exact branch and bound

Fix a diameter pair and normalise it to `A = (0,0)`, `B = (1,0)`; the
diameter is 1.  The squared distances of the other classes are
`0 < u < v < w < 1` (`u_0=u, u_1=v, u_2=w, u_3=1`).  Every other point `P`
has `|PA|^2 = u_i`, `|PB|^2 = u_j` for some `i, j`, and is determined up to
the mirror by

    P = (x, s h),   x = (u_i - u_j + 1)/2,   h^2 = u_i - x^2,   s = ±1.

An **item** is `(i, j, s)`; a **case** is a 7-subset of the 32 items (at most
one point per `(i,j,s)`; the two mirrors are the only points sharing
`(i,j)`).  The gauge group (24 elements: permutations of `u,v,w`,
`A<->B`, mirror) acts on cases; there are **129,313** orbits for
`q <= 5` (`q` counts incidences with the diameter label, which Hopf–Pannwitz
bounds), independently confirmed by Burnside's lemma (`cases_n9.py`).

For a profile `{a,b,c,m_D}` and a case, the anchor already accounts for
`base_t` pairs of class `t`, so the 21 pairs among the seven points must
realise exactly `k_t = count_t - base_t`.  For every assignment of
`a,b,c` to the three classes the search runs an exact branch and bound over
boxes `(u,v,w) in (0,1)^3`, `u<v<w`, using fixed-point interval arithmetic
with denominator `2^64` and outward rounding (`anchored.py`).  A box is
discarded only when a **necessary** condition fails:

* a pair distance interval meets no class interval, or is provably 0
  (coincident points) or `> 1` (beyond the diameter);
* the 21 point-point pairs cannot be matched to the classes with the exact
  remaining multiplicities;
* in the graph of pairs forced into one class: a `K4` (no four pairwise
  equidistant points in the plane) or an edge with three common neighbours
  (two circles meet in at most two points);
* the triangle inequality fails on distance intervals.

A profile is **decided impossible** when every compatible case and every
assignment is pruned, i.e. every box is discarded.  A box of width
`2^-40` that survives is reported as OPEN (undecided) instead.  Every
prune is monotone under sub-boxes, so a finer subdivision can only prune
more: with no survivor at `2^-40` there is none at any finer width, and
`eps = 40` is not a tuning parameter of the result.

## Certificate: files and exact commands

    cd erdos/132/n9
    python3 profiles_n9.py          # the 16 profiles (k = 4 is forced)
    python3 selftest.py             # interval / matching / profile / Burnside
    python3 test_gram9.py           # Gram controls: square, pentagon,
                                    #   hexagon+centre, nonagon-6, K4/K5
    python3 test_fm_n9.py           # Fourier-Motzkin cone soundness
    python3 control_nonagon.py      # anchored positive control (nonagon)
    python3 decide_profiles.py      # all 16 profiles -> results_all.json

`python3 decide_profiles.py` takes about an hour on 16 cores (it caches the
129,313 case orbits in `cases.pkl` on the first run).

Key output is in `decide_all.log` (reproduced below); the driver also writes
`results_all.json`.

## Results

```
(15, 10, 10, 1): cases=1416 runs=4248 pruned=4248 survivor=0 cap=0 nodes=539846 15.0s
(14, 11, 10, 1): cases=1416 runs=8496 pruned=8496 survivor=0 cap=0 nodes=1095590 31.8s
(14, 10, 10, 2): cases=10740 runs=32220 pruned=32220 survivor=0 cap=0 nodes=3614874 105.4s
(13, 12, 10, 1): cases=1416 runs=8496 pruned=8496 survivor=0 cap=0 nodes=1102180 32.3s
(13, 11, 11, 1): cases=1416 runs=4248 pruned=4248 survivor=0 cap=0 nodes=554000 15.9s
(13, 11, 10, 2): cases=10740 runs=64440 pruned=64440 survivor=0 cap=0 nodes=7300388 208.4s
(13, 10, 10, 3): cases=36271 runs=108813 pruned=108813 survivor=0 cap=0 nodes=9087149 268.9s
(12, 12, 11, 1): cases=1416 runs=4248 pruned=4248 survivor=0 cap=0 nodes=556292 16.4s
(12, 12, 10, 2): cases=10740 runs=32220 pruned=32220 survivor=0 cap=0 nodes=3659368 107.3s
(12, 11, 11, 2): cases=10740 runs=32220 pruned=32220 survivor=0 cap=0 nodes=3673196 101.7s
(12, 11, 10, 3): cases=36271 runs=217626 pruned=217626 survivor=0 cap=0 nodes=18286314 518.3s
(12, 10, 10, 4): cases=73035 runs=219105 pruned=219105 survivor=0 cap=0 nodes=14630995 404.8s
(11, 11, 11, 3): cases=36271 runs=36271 pruned=36271 survivor=0 cap=0 nodes=3055901 86.9s
(11, 11, 10, 4): cases=73035 runs=219105 pruned=219105 survivor=0 cap=0 nodes=14681005 412.3s
(11, 10, 10, 5): cases=107627 runs=322881 pruned=322881 survivor=0 cap=0 nodes=18055089 501.4s
(10, 10, 10, 6): cases=129313 runs=129313 pruned=129313 survivor=0 cap=0 nodes=6680497 186.1s
```

Totals: 16 profiles, 1443950 runs, 106572684 boxes visited, every run pruned (no survivor, no cap).

All 16 profiles are decided: for every profile every compatible case and
every assignment was pruned -- no surviving box, no node cap hit.  Hence no
9-point set in the plane has exactly one rare distance.

## Controls and adversarial checks

* **Nonagon** (`control_nonagon.py`), positive control of the anchored
  search: with anchor V0-V4 the bookkeeping gives base `(4,4,4,3)`; with the
  nonagon's true profile `(9,9,9,9)` the search keeps survivor boxes and
  the true squared distances `(u,v,w)` lie in one of them; `prune` at the
  true box is `True` and at a wrong box `False`.  A counterexample profile
  is pruned -- which is no proof, just a discrimination check.
* **Gram controls** (`test_gram9.py`): square (feasible, rational point
  `x = 2`), regular pentagon (feasible), hexagon+centre (feasible, rational
  point `(3,4)`), nonagon on 6 vertices (not infeasible).  Negative
  controls: 4 and 5 pairwise equidistant points are infeasible.
* **Interval arithmetic** (`selftest.py`): 30,000 random interval triples,
  every computed interval contains the exact rational result.
* **Matching** (`selftest.py`): 2,000 random instances agree with brute
  force.
* **Case enumeration** (`selftest.py`): 129,313 orbits == Burnside.
* **Fourier-Motzkin cone** (`test_fm_n9.py`, for the colouring engine):
  400 random systems, 0 unsound.

## What is NOT proved

* Nothing about `n != 9`; the general Erdos #132 question remains open.
* Hopf-Pannwitz (the diameter class is rare) is used as a classical
  theorem, not reproved here; Theorem A from `../structural/README.md` is
  taken as proved (its arithmetic is re-checked by `profiles_n9.py`).
* The implementation is not formally verified.  Its trust rests on exact
  integer arithmetic, the soundness argument for each prune, the
  self-tests and the positive control above.
* The branch and bound only certifies IMPOSSIBILITY.  A box that survives
  at width `2^-40` is reported as OPEN (undecided); this run has none.
* The direct generalisation of the n7 colouring pipeline to K9
  (`enumerate_n9.py` + `gram9.py`) is implemented and its cone and Gram
  parts are tested, but it is not run to completion: the number of partial
  colouring orbits grows by a factor ~40 per level (`1, 4, 20, 276,
  10616, ...` for profile `(10,10,10,6)`), which is exactly why the
  structural anchored search was used instead.

## One-sentence summary

Exhausting the 129,313 gauge orbits of diameter-anchored cases with exact
interval arithmetic decides all 16 possible counterexample profiles as
impossible, so every 9-point set in the plane has at least two rare
distances.
