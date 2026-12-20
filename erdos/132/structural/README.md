# Structural line for Erdos #132: can exactly one distance class be rare?

## The claim studied

For a finite set `A` of `n` points in the plane and a distance `d`, let
`m_A(d)` be the number of unordered pairs of points of `A` at distance
`d`, and let `d_1 < ... < d_k` be the distinct distances (classes).
A class is **rare** when `1 <= m_A(d) <= n`.
The diameter class is always rare (Hopf-Pannwitz: `m_A(D) <= n`), so the
question is whether a second rare class is forced.

Known counterexamples (exactly one rare class): `n = 3` (equilateral
triangle, one class with 3 pairs) and `n = 4` (two equilateral triangles
glued along an edge: squared distances `1 (x5), 3 (x1)`).
Whether a counterexample exists for any `n >= 5` is open in general
(see `../REPORT.md` for the project state).

## Results of this directory

### Theorem A (sharpened reduction; exact, no external input beyond HP)

If a set of `n` points has exactly one rare class and `k` distance
classes, then

1. the rare class is the diameter class `D`;
2. `k = floor(n/2)` **exactly** (not merely `k <= n/2`);
3. the profile is forced:
   - `n = 2k`: `m(D) = 1` and every other class is exactly `n+1`;
   - `n = 2k+1`: `m(D) <= (n+3)/2 = k+2` and every other class is
     `>= n+1`; if `m(D) = k+2` then every other class is exactly `n+1`.

Proof. Let `m_D` be the diameter class. By Hopf-Pannwitz `1 <= m_D <= n`,
and every other class has `>= n+1` pairs. With `C(n,2)` pairs in total,

    C(n,2) = m_D + sum_{s<k} m_s,   1 <= m_D <= n,   m_s >= n+1,

so `1 + (k-1)(n+1) <= C(n,2) <= n + (k-1)(n+1)`, i.e.

    k >= 1 + (C(n,2) - n)/(n+1)     and     k <= 1 + (C(n,2) - 1)/(n+1).

The two bounds differ by `(n-1)/(n+1) < 1` and both round to `floor(n/2)`
(checked exactly in `scripts/profiles.py` for `n <= 400`), hence
`k = floor(n/2)`.  The profile statements follow by substituting `k`;
for `n = 2k` the upper bound gives `m_D <= 1`, for `n = 2k+1` it gives
`m_D <= k+2`.  QED.

**Corollary (the size bound is vacuous).** Since `k = floor(n/2)` and
`g(k) >= 2k+1 >= n` (regular odd polygon), the necessary condition
`n <= g(k)` holds automatically in every counterexample.  No bound of
the form `n <= g(k)` can ever rule out a counterexample.

**Equivalent reformulation.** Because `k = floor(n/2)` is forced, the
conjecture "no counterexample for `n >= n0`" is *equivalent* to:
for every `k` with `2k >= n0`, every planar `k`-distance set with
`n = 2k` or `n = 2k+1` points has at least two rare classes.
This is the exact form the structural line has to prove.

### Theorem B (subcases settled by local proofs)

- **Collinear sets never have exactly one rare class** (`n >= 3`).
  For a fixed distance `d` on a line the pairs `{x, x+d}` form a graph of
  maximum degree 2 with no cycle, hence `m(d) <= n-1`: every class is rare.
- **Concyclic sets never have exactly one rare class** (`n >= 4`).
  For a fixed chord length, every point has at most one partner on each
  side, so the pairs form a graph of maximum degree 2 (paths and cycles),
  hence `m(d) <= n`: every class is rare.
- **Regular polygons.** A regular `m`-gon has `floor(m/2)` classes.  For
  odd `m = 2k+1` every class has exactly `m = n` pairs: this is the
  extremal family of the task, and it has `k` rare classes, not one.
  For even `m` the non-diameter classes have `m` pairs and the diameter
  has `m/2`.

### Theorem C (exact classification for k = 2; computational certificate)

Exhaustive exact search over all 2-colourings of `K_n`, `n <= 6`
(`scripts/two_distance.py`, integer/Fraction arithmetic, Schoenberg's
criterion plus exact Sturm sign evaluation at algebraic eigenvalues):

- `n = 6`: no planar 2-distance set exists, so **g(2) = 5**;
- `n = 5`: the only planar 2-distance set is the regular pentagon,
  profile `(5,5)`, i.e. **two** rare classes;
- `n = 4`: six realisable colourings (including the square `(2,4)`, the
  equilateral triangle plus centre `(3,3)`) and the glued triangles
  `(1,5)`, the only one with exactly one rare class.

So for `k = 2` the counterexamples are exactly `n = 3` (equilateral) and
`n = 4` (glued triangles).

### Theorem D (bounds on g(k); exact integer data)

- `g(k) <= C(k+2,2)` (polynomial method; proof in the project report).
- `g(k) >= 2k+1` (regular `(2k+1)`-gon).
- Grid lower bounds: the `m x m` grid has `m^2` points and
  `k = #distinct squared distances`, so `g(k) >= m^2`.  Exact data
  (`scripts/bounds.py`): at `m = 40`, `k = 653` and
  `g(653) >= 1600 > 1307 = 2*653+1`.  Hence `g(k) = 2k+1` is already
  FALSE for `k = 653` (and for many smaller k): the "best conceivable"
  case does not hold in ranges we can certify.
- The regular polygon is not the unique maximal `k`-distance set: the
  regular hexagon plus its centre has `n = 7 = 2k+1` points, `k = 3`
  classes `12, 6, 3` and **two** rare classes (verified exactly).

## The exact obstruction

By Theorem A a counterexample must be a `k`-distance set with
`n in {2k, 2k+1}` and profile

    n = 2k:    (1, n+1, ..., n+1)
    n = 2k+1:  (m_D, n+1, ..., n+1),  1 <= m_D <= k+2.

What is missing is a classification, for every `k`, of the `k`-distance
sets with `2k` or `2k+1` points, together with a rigidity statement
that each of them has at least two rare classes.  At present:

- `k <= 2` is settled here (Theorem C);
- for `k >= 3` nothing is proved in this directory; the literature
  values for small `k` quoted in `../REPORT.md` are NOT verified here;
- the naive tools do not close it: `n <= g(k)` is vacuous (Corollary),
  and `g(k)` is provably larger than `2k+1` in certified ranges
  (Theorem D), so no argument of the form "maximal k-distance sets are
  regular polygons" can work (hexagon+centre is a counterexample to that
  premise).
- the range left open is `k >= 3` (`n >= 7`), i.e. everything beyond the
  exactly solved `k = 2`.

## Certificate: files and how to rerun

    cd erdos/132/structural
    python3 scripts/profiles.py        # reduction arithmetic   -> results/profiles.txt
    python3 scripts/polygons.py        # structured families
    python3 scripts/bounds.py          # g(k) bookkeeping
    python3 scripts/two_distance.py    # exact k=2 classification (about 20 s)
    sh scripts/run_all.sh              # all of the above

Files:

- `scripts/exactmath.py` - exact rational linear algebra, polynomial gcd,
  Sturm root counting, sign of a polynomial at an algebraic root.
- `scripts/profiles.py` - Theorem A, checked for `n <= 400`.
- `scripts/polygons.py` - Theorem B data, the `n = 4` example, the
  hexagon+centre example, grids.
- `scripts/bounds.py` - Theorem D.
- `scripts/two_distance.py` - Theorem C (exhaustive, exact).
- `results/` - saved outputs.

Key output lines:

    sharpened: exactly-one-rare forces k = n//2 exactly (n = 3..400)
    regular polygons m=3..200: every class is rare (count <= n); odd m: all classes have exactly n=m pairs
    n=4 glued triangles: squared-distance classes {1: 5, 3: 1}, rare classes [1]
    hexagon+centre: n=7, k=3, profile [3, 6, 12], rare classes [3, 6] (two!)
    n=5: 6 colourings feasible ..., 1 iso class ... profile (5, 5)  rare classes 2
    n=6: 0 colourings feasible ..., 0 iso classes

## What is NOT proved

- No counterexample for `n >= 5` (or for `n >= n0`): NOT proved.
  No value of `n0` is established.
- The classifications of `k`-distance sets for `k >= 3` are not
  available here.
- Hopf-Pannwitz (`m(D) <= n`) is used as a literature input, not
  reproved.
- Literature claims for small `n` (from `../REPORT.md`) are not
  independently verified in this directory.
