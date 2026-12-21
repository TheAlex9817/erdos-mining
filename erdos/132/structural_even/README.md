# Erdos #132, even n = 2k: exact lens certificate

## What is claimed here

For a finite set `A` of `n` points in the plane let `m_A(d)` be the number of
pairs at distance `d`; a distance is **rare** when `1 <= m_A(d) <= n`.  The
diameter is always rare (Hopf-Pannwitz), so a set with exactly one rare class
is a *counterexample*.

Theorem A of `../structural/README.md` (exact, using only Hopf-Pannwitz):

> a counterexample with `n = 2k` points has exactly `k` distance classes,
> the diameter class has exactly **one** pair, and every other class has
> exactly `n+1 = 2k+1` pairs.

This directory turns that reduction into an exact decision procedure for one
`k` at a time and runs it:

| k | n | status |
|---|---|--------|
| 2 | 4 | counterexample exists (two equilateral triangles glued along an edge), `u = 1/3`; the search finds it (positive control) |
| 3 | 6 | **CERTIFIED**: no counterexample |
| 4 | 8 | **CERTIFIED**: no counterexample (independent of `../n8`) |
| 5 | 10 | not certified: 111 949 orbits, at least 6 CPU-days |
| >= 6 | >= 12 | not certified; case counts in the obstruction section |

Odd `n` is not treated here (it is the other half of the problem).

## The lens reduction (exact)

Normalise the unique diametral pair to `A = (0,0)`, `B = (1,0)`.  Every other
point `P` has `|PA| < 1`, `|PB| < 1`, so it lies in the lens and `0 < x_P < 1`.
Its two distances belong to the `k-1` remaining squared classes
`u_0 < ... < u_{k-2}`, all in `(0,1)`.  With the label `(i,j,s)`
(`s = sign` of the y-coordinate):

    P = (x, s*h),   x = (u_i - u_j + 1)/2,   h^2 = u_i - x^2
                    = (4 u_i u_j - (1 - u_i - u_j)^2)/4.

Points with the same `(i,j)` are mirror images through the line `AB`, so each
label occurs at most twice.  A **case** is a set of `2k-2` items among the
`2(k-1)^2` possible ones.  For class `t` the exact pair count is

    m_t = (n+1) - a_t - b_t,

where `a_t = #{P : |PA|^2 = u_t}`, `b_t = #{P : |PB|^2 = u_t}`, and the
`C(n-2,2)` mutual distances of the lens points must realise these counts.

The gauge group is `S_{k-1}` (class relabelling) x `{A<->B}` x `{mirror}`, of
order `4 (k-1)!`; a geometric solution can be relabelled, so one
representative per orbit suffices.  `enumerate_cases` generates a covering
set (classes are normalised by first appearance, which is idempotent, hence
every orbit has a representative); `burnside_orbits` counts orbits
independently.

## The decision procedure

Branch and bound over the open cube `(0,1)^{k-1}` with exact fixed-point
intervals (denominator `2^64`, outward rounding).  A box is discarded only
when one of these necessary conditions provably fails:

1. `u_t in (0,1)` for every class.
2. Unique diameter: every pair except `AB` has distance `< 1` (interval lower
   bound compared with 1, no tolerance).
3. Pair/class intersection: every pair's squared-distance interval meets some
   class interval.
4. Exact count matching: the `C(n-2,2)` lens-lens pairs are matchable to the
   classes with the exact counts `m_t` (bipartite b-matching, Kuhn).
5. Rigidity: in the graph of pairs whose interval lies inside a single class,
   there is no `K4` (no four pairwise equidistant points in the plane) and no
   edge with three common neighbours (two circles meet at most twice).
6. Triangle inequality on interval distances (signed heights).
7. Optional Cayley-Menger: for every 4-tuple the 3x3 Gram determinant contains
   0 (it is exactly 0 in the plane) and its 2x2 principal minors are `>= 0`.

A box surviving to width `2^-40` is reported as a survivor; a run is complete
when there is no survivor and no capped case.

## Results

Exact runs (`certificate_k3.log`, `certificate_k4.log`) against the target
profile `(1, n+1, ..., n+1)`:

| k | n | cases | orbits | B&B nodes | capped | survivor cases | time |
|---|---|---|-------|-----------|--------|----------------|------|
| 3 | 6 | 23 | 16 | 2 739 | 0 | 0 | 1.5 s |
| 4 | 8 | 3 372 | 870 | 2 504 874 | 0 | 0 | 2 511.8 s |

**Certificate.** For `k = 3` and `k = 4` every gauge orbit is represented in
the covering set and every represented case is pruned by the exact branch and
bound: there is no survivor box of width `2^-40` and no case hit the node cap.
Hence no set of 6 or of 8 points has exactly one rare distance.

For `k = 2` (`n = 4`) the only case is a mirror pair: the mirror distance
`4u-1` must be the single class `u`, so `u = 1/3`, realized by the glued
triangles; the search returns survivor boxes around `1/3` (positive control).

`k >= 5` is not certified; see the obstruction section.

## Adversarial checks (`selftest.py`)

- interval arithmetic: 20 000 random rational trials, no containment failure;
- matching: 2 000 random instances against brute force, no mismatch;
- case generation: orbit count equals Burnside for `k = 2,3,4` (1, 16, 870);
- positive control `n = 4`: the glued equilateral triangles (profile `{1,5}`)
  must survive, and a survivor box must contain `u = 1/3`: PASS;
- positive control regular `2k`-gon: seen as a `k`-distance set with the
  diameter admitted as an extra class it must survive, with boxes containing
  `u_t = sin^2(pi t / 2k)`, for `k = 3,4`: PASS (exercises every prune,
  including Cayley-Menger);
- negative control: the octagon case evaluated against the counterexample
  profile `(1,9,9,9)` at its own classes must be pruned: PASS.
- gauge-free re-run for `k = 3`: all `C(8,4) = 70` raw label subsets (no orbit
  reduction at all) are pruned -- 8 616 nodes, 0 survivors, 0 capped -- so the
  k=3 conclusion does not depend on the covering-set argument.

Two soundness risks in machinery of the same style as `../n8` were identified
and are **not** used here: (i) restricting boxes to an ordering `u_0 < u_1 < ...`
is not a gauge choice once only one representative per case orbit is searched
(the representative's own solution may be unordered); (ii) using unsigned
heights `h` instead of the signed coordinate in the triangle inequality
compares wrong distances for opposite-sign pairs.  This implementation keeps
the full cube and signed heights.

## What is proved for general k, and the exact gap

Proved (here or in `../structural`):

- the reduction to the profile `(1, n+1, ..., n+1)` (Theorem A);
- the lens normalisation and the label bound (at most two points per label);
- Hopf-Pannwitz applied to the set with the point `A` removed: the remaining `n-1` points have
  diameter `sqrt(u_{k-1})`, attained `n+1-a_{k-1}` times, hence
  `a_{k-1} >= 2`; symmetrically `b_{k-1} >= 2`; applied to the lens points:
  `m_{k-1} <= n-2`, hence `a_{k-1} + b_{k-1} >= 3`;
- the pair count is exactly saturated, `C(n,2) = 1 + (k-1)(n+1)`, so no
  argument using only class sizes can rule out the profile.

Missing (any one would settle the even case for every `k`):

- a bound `m(d_2) <= n` on the second largest distance `d_2` (then `d_2` is a
  second rare class, for every `n >= 5`; it fails for `n = 4`, where the glued
  triangles have `5 = n+1` pairs at `d_2`, so a proof must use `n >= 5`);
- a classification or rigidity theorem for `k`-distance sets with `2k` points;
- a proof that a counterexample is in convex position (Altman-Fishburn [LIT]
  then settles even `n >= 8`, since no convex family has this profile).

## What is NOT proved

- No statement for `k >= 5` is certified here.
- Impossibility for all `k` is **not** proved; see the obstruction section.
- Hopf-Pannwitz is a literature input, not reproved.
- The computation is not formalised in a proof assistant; it rests on exact
  arithmetic, the soundness of each prune and the self-tests.

## The exact obstruction for general k

Number of cases, raw and up to the gauge group (`burnside_orbits`):

| k | n | raw `C(2(k-1)^2, 2k-2)` | orbits |
|---|---|------------------------|--------|
| 2 | 4 | 1 | 1 |
| 3 | 6 | 70 | 16 |
| 4 | 8 | 18 564 | 870 |
| 5 | 10 | 10 518 300 | 111 949 |
| 6 | 12 | 10 272 278 170 | 21 539 758 |
| 7 | 14 | 15 363 284 301 456 | 5 360 152 669 |
| 8 | 16 | 32 626 924 340 528 840 | 1 626 750 752 022 |

Measured cost per case (one core): `k = 4` 0.74 s on average (2 511.8 s for
3 372 cases), `k = 5` about 4.7 s on the first 50 cases (which are cheaper
than average at `k = 4`), i.e. at least 6 CPU-days for the 111 949 orbits.
Hence the exact search is feasible for `k <= 4` and out of reach from `k = 5`
on.

No general theorem closes the gap.  The general inputs used so far are
Hopf-Pannwitz and the pair count `C(n,2) = 1 + (k-1)(n+1)`, which is *exactly*
saturated by the profile, so no counting argument can improve on it (Lemma 1
of `../quantitative/REPORT.md` is tight here).  What a proof for all `k`
needs is a new rigidity or classification statement for `k`-distance sets
with `2k` points -- for instance a bound `< n+1` on the multiplicity of the
second largest distance, or a proof that such a set is in convex position.
(The convex case for even `n >= 8` is classified by Altman-Fishburn [LIT,
quoted from `../quantitative/REPORT.md`, not verified here]; if a
counterexample were convex it would have to be one of the regular families,
which have profile `(n,...,n)` or `(n-1,...,n-1)`, never `(1,n+1,...,n+1)`.)
None of these statements is available.

## How to rerun

    python3 selftest.py            # adversarial checks, ALL PASS
    python3 search.py 3 200000 40  # k = 3  (~1 s)
    python3 search.py 4 200000 40  # k = 4  (~42 min)
    sh run_all.sh                 # everything, writes certificate_k*.log

Files: `lens.py` (engine), `search.py` (driver), `selftest.py`,
`run_all.sh`, `growth.py`, `certificate_k3.log`, `certificate_k4.log`,
`k5_evidence.log`.
Environment: Python 3.15, standard library only.
