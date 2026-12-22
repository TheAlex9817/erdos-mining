# Erdős #132 · general_growth: attacking the popular-class bound in the window

**Status: mixed.** Hypothesis (a) of the brief is reformulated as one exact
inequality `W`, which is proved sufficient for both questions of #132, proved
at the bottom of the window in convex position, disproved outside convex
position, shown to be unreachable by counting or by the isosceles identity,
and verified exactly in every convex family computed. `W` itself is **OPEN**.

Tags, as in the rest of `erdos/132`:

- **PROVED** (PROBADO): complete argument in this document;
- **EXACT** (EXACTO): exact integer or rational arithmetic in `scripts/`,
  output in `results/`, reproducible with `sh scripts/run_all.sh`;
- **LITERATURE** (LITERATURA): quoted input, not verified here;
- **CONDITIONAL** (CONDICIONAL): depends on a LITERATURE input;
- **OPEN** (ABIERTO): not known.

## 0. Answer in one paragraph

Let `X` be `n` points of the plane with `k` distance classes, `m(d)` pairs at
distance `d`, and call a class **rare** when `1 <= m(d) <= n`; let `R` be the
number of rare classes and `N = k - R` the popular ones. The brief's
hypothesis (a) asks for `N <= (1-eps)s + C` in the window
`s = k - floor(n/2)`. With `eps = 1`, `C = 0` it is the single statement

    W:   N <= max(s, 0)        (equivalently  R >= min(k, floor(n/2))),

and `W` alone implies both questions of #132: `R >= 2` for `n >= 5`, and
`R -> infinity` (Theorem 1). I prove `W` for collinear and concyclic sets
(Theorem 4) and for convex sets with `s <= f(n)` from Fishburn's threshold
(Theorem 2), and quote it for convex sets at `s = 0` (Theorem 3,
Altman-Fishburn classification). I show that `W` is FALSE for non-convex sets
(5x5 grid: `N = 5`, `s = 2`; 12x12 grid: `N = 28`, `s = -2`; regular N-gon plus
centre exactly when `6 | N`; subsets of the listed maximal sets) and that no counting argument can prove it: for
every odd `n` there is a profile with `k = floor(n/2)+1`, `R = 2`,
`N = (n-3)/2` that satisfies the pair count exactly (Proposition 5), and the
isosceles identity is provably too weak (Lemmas 6-7 plus exact cap counts).
In every convex example computed (all convex subsets of the 5x5 grid for
`n <= 9` and of the 6x6 grid for `n <= 8`, random convex lattice polygons,
regular polygons, caps) `W` holds: no convex counterexample was found. The first open rung is `s = 1`: it is implied by `f(n) >= 1` but
strictly weaker, and remains **OPEN**.

## 1. Why (a), and not (b) or (c)

The three hypotheses of the brief are not symmetric.

1. **(a) is sufficient for the target.** `N <= s` is exactly `R >= floor(n/2)`
   (Theorem 1), so the qualitative question `R -> infinity` follows from a
   bound on the number of popular classes, and the `eps`-form gives
   `R >= floor(n/2) + eps s - C`.
2. **(a) is weaker than (b).** `f(n) >= 1` implies `W` at `s = 1` (section 5)
   but not conversely, so `W` is a strictly weaker target than Fishburn's
   threshold; and `f(n) -> infinity` is stronger than Fishburn's conjecture
   that `f` is unbounded. The classification of convex n-gons with
   `floor(n/2)+s` distances, `s >= 1`, which (b) would need, does not exist
   beyond `s = 0`.
3. **(c) is answered negatively.** Section 4 shows that the pair count and the
   isosceles count - the identities that exist - cannot separate the saturated
   profile from a real one. An identity strong enough to do it would be a
   rigidity statement about near-maximal distance sets, i.e. hypothesis (a)
   again.

So (a) is the only one of the three that is both useful and not already blocked
by a missing classification.

## 2. Setup and the pair count

`X` is a finite set of `n` points of the plane, `D(X)` its set of realised
distances, `k = |D(X)|`, `m(d) = m_X(d)` the number of unordered pairs at
distance `d`. A class is **rare** if `1 <= m(d) <= n`, **popular** if
`m(d) >= n+1`; `R` counts the rare classes, `N = k - R` the popular ones, and
`s = k - floor(n/2)` is the window coordinate.

**Lemma 1 (pair count) [PROVED].** `R >= (k(n+1) - C(n,2)) / n`.

*Proof.* Every rare class has `m >= 1` and every popular class `m >= n+1`, so
`C(n,2) = sum_d m(d) >= R + (k-R)(n+1) = k(n+1) - Rn`. Divide by `n`. QED

Lemma 1 is the only inequality that the pair count gives; in the window it
reads `R >= s+1` (n odd) or `R >= s+2` (n even) for `s >= 1` (exact
substitution, verified in `scripts/window.py`). Everything below concerns what
it cannot give.

## 3. The window inequality W and what it implies

`W(X)` denotes `N(X) <= max(s(X), 0)`.

**Theorem 1 [PROVED].** For every `X`, `W(X)` is equivalent to
`R >= min(k, floor(n/2))`. If `W(X)` holds then `R >= 2` for `n >= 5`, and
`R(X) -> infinity` along every sequence with `n -> infinity` satisfying `W`.

*Proof.* `R = k - N`, so `N <= max(s,0)` is `k - R <= max(k - floor(n/2), 0)`,
i.e. `R >= k - max(k - floor(n/2), 0) = min(k, floor(n/2))`; the equivalence is
an identity (checked exactly for `n <= 40` and on 200000 random triples up to
`n = 2000` in `scripts/window.py`). For `n >= 5`, `floor(n/2) >= 2` and
`k >= 2` (Lemma 2), so `R >= 2`. For the limit: if `k` stays bounded then
`n <= g(k)` is bounded (the maximum size of a planar k-distance set is finite
[LITERATURE, polynomial method]), contradiction; hence `k -> infinity` and
`min(k, floor(n/2)) -> infinity`. QED

**Lemma 2 [PROVED].** `n >= 4` points of the plane realise at least 2
distances.

*Proof.* If `k = 1` all pairs have the same length, so the points are pairwise
equidistant. Three pairwise equidistant points form an equilateral triangle,
whose circumradius is `side/sqrt(3) != side`; a fourth point equidistant from
all three would have to be the circumcentre. QED

**Theorem 2 (bottom of the window) [PROVED from LITERATURE].** Let `X` be
convex, `n >= 7`, and `s <= f(n)` (Fishburn's threshold, [F95, Prop. 1]). Then
`N = 0`.

*Proof.* [F95] gives that all vertices lie on a circle and among the vertices
of a regular polygon. For a fixed chord length every point has at most two
partners on the circle (one on each side), hence `m(d) <= n` for every `d`, i.e.
`N = 0`. QED

**Theorem 3 (`s = 0`) [LITERATURE].** Let `X` be convex with `k = floor(n/2)`.
Then `N = 0`. This is Altman's equality case as classified by Fishburn: for odd
`n` the regular n-gon, for even `n >= 8` the regular n-gon or the regular
(n+1)-gon with one vertex deleted, and finitely many extra classes for
`n = 4, 6`; in every case each distance occurs at most `n` times [A63, F95].
The step "classified polygons have every multiplicity <= n" is [PROVED]
(same circle argument as in Theorem 2).

**Theorem 4 [PROVED].** `W` holds for every collinear `X` and every concyclic
`X`.

*Proof.* On a line, for a fixed `d` the pairs `{x, x+d}` form a subgraph of a
path (degree at most 2, no cycle), so `m(d) <= n-1`. On a circle a chord length
has at most two partners at each point, so `m(d) <= n`. In both cases `N = 0`.
QED

## 4. Counting cannot prove W: saturation

**Proposition 5 (saturated profiles) [EXACT].**

- odd `n = 2t+1`: the profile `(n+1, ..., n+1, 1, t+1)` with `t-1` entries
  `n+1` has `k = t+1`, `R = 2`, `N = t-1` and total `C(n,2)`;
- even `n = 2t`: the profile `(n+1, ..., n+1, n, 1, 1)` with `t-2` entries
  `n+1` has `k = t+1`, `R = 3`, `N = t-2` and total `C(n,2)`.

Hence every consequence of `sum m = C(n,2)` and of the rare/popular split holds
for these profiles, while `N > max(s,0)` already for `n = 7` (odd) and
`n = 8` (even); at `n = 51` the odd profile has `N - s = 23`. The odd profile
even allows a diameter class of multiplicity `t+1 <= n`. So the pair count alone
can never prove `W`: some geometric input beyond multiplicities is needed.

Verified for `n <= 51` in `scripts/window.py`, which checks the total, `k`, `R`
and the admissibility of the largest rare entry.

**The isosceles identity does not close the gap either.**

**Lemma 6 [PROVED].** In convex position the number `I(X)` of isosceles
triangles of `X` (counted once per apex) satisfies `I <= n(n-1)`.

*Proof.* For a base `{a,b}` the apices `v` with `|va| = |vb|` lie on the
perpendicular bisector of `ab`; a line meets the boundary of a convex polygon
in at most two points, so each of the `C(n,2)` bases is counted at most twice.
QED

**Lemma 7 [PROVED].** A popular class `d` forces
`I_d := sum_v C(r_v(d), 2) >= n+4`, where `r_v(d)` is the number of points at
distance `d` from `v`.

*Proof.* `sum_v r_v(d) = 2m(d) >= 2n+2` and `x -> C(x,2)` is convex, so
`I_d >= n * C((2n+2)/n, 2) = (n+1)(n+2)/n > n+3`. QED

**Corollary [PROVED].** `N <= n(n-1)/(n+4) < n`. The saturated profile needs
`I >= (t-1)(n+4) ~ n^2/2`, far below `n(n-1)`; and triangular caps already have
`I/n^2 = 0.521, 0.547, 0.562, 0.536` [EXACT], above `1/2`. So no isosceles-count
argument can exclude saturation: exact data in `scripts/window.py`,
`scripts/families.py`.

## 5. The first open rung: s = 1

At `s = 1`, `W` says: **at most one popular class**. By Theorem 2 it holds
whenever `f(n) >= 1` (so `n = 7` is a proved case [LIT]), and it is strictly
weaker than `f(n) >= 1`: it excludes a popular class, not a non-circular
polygon whose classes are all rare. `W` at `s = 1` is **OPEN** for every `n`
with `f(n) = 0`.

Two remarks relate it to the rest of `erdos/132`:

- `H2` (`m(d_2) <= n`, `../structural_fix`) would forbid the saturated odd
  profile, whose second largest class is popular, but it gives no bound on
  `N`: other classes may still be popular. `H2` is **OPEN**.
- `W` at `s <= 0` in convex position is Theorem 3 [LIT]; outside convex
  position `W` is FALSE (section 6), so `W` gives no route to question (Q1) in
  general position, where it remains **OPEN**.

## 6. Exact certificates

Everything below is integer arithmetic; reproduce with `sh scripts/run_all.sh`
(about 20 s). The 6x6 exhaustive line is a separate command (about 2 minutes).

### 6.1 Structured families (`scripts/families.py` -> `results/families.txt`)

| family | range | (n, k, R, Npop, s) | W |
|---|---|---|---|
| F1 regular P-gon (convex) | 5 <= P <= 200 | (P, P//2, P//2, 0, 0) | holds with equality |
| F2 regular P-gon minus a vertex (convex) | 6 <= P <= 120 | (P-1, P//2, P//2, 0, 1 if P even else 0) | holds |
| F3 regular P-gon plus centre (NOT convex) | 4 <= P <= 120 | Npop = 1 and s = 0 exactly when 6 divides P, else Npop = 0 | **fails exactly when 6 divides P** |
| F5 triangular caps (convex) | see table | Npop = 1, s >= 10 | holds |

F3 example (the minimal failure is `P = 6`): the hexagon plus centre has
`n = 7`, `k = 3`, profile `(12, 6, 3)`, so `R = 2`, `Npop = 1`, `s = 0`; the
radius equals the chord of step `P/6`, which doubles that class. For
`P = 120`: `n = 121`, `k = 60`, `R = 59`, `Npop = 1`, `s = 0`, largest
multiplicity 240.

Caps (`p = 0` plus every lattice point of norm `r^2` with `y > 0`):

| r^2 | n | k | R | N | s | max m |
|---|---|---|---|---|---|---|
| 2401 | 11 | 15 | 14 | 1 | 10 | 15 |
| 117649 | 15 | 23 | 22 | 1 | 16 | 21 |
| 5764801 | 19 | 30 | 29 | 1 | 21 | 27 |
| 405769 | 31 | 81 | 80 | 1 | 66 | 45 |
| 3286969 | 31 | 77 | 76 | 1 | 62 | 45 |

All caps are convex (checked exactly) and satisfy `W` with `N = 1`.

Grids (`m x m`, NOT convex; `results/families.txt`):

| m | n | k | R | N | s | W |
|---|---|---|---|---|---|---|
| 2 | 4 | 2 | 2 | 0 | 0 | holds |
| 3 | 9 | 5 | 4 | 1 | 1 | holds |
| 4 | 16 | 9 | 6 | 3 | 1 | **fails** |
| 5 | 25 | 14 | 9 | 5 | 2 | **fails** |
| 8 | 64 | 33 | 20 | 13 | 1 | **fails** |
| 10 | 100 | 50 | 29 | 21 | 0 | **fails** |
| 12 | 144 | 70 | 42 | 28 | -2 | **fails** |

So convexity (or at least one-dimensionality/concyclicity) is essential to
`W`, and the popular-class count of general sets is unbounded in the window.

### 6.2 Exhaustive convex enumeration (`scripts/convex.py` -> `results/convex.txt`)

Complete DFS over convex-position subsets (sound and complete: subsets of a
convex set are convex, supersets of a non-convex set are not).

| grid | n | convex sets | min R | max N | W violations |
|---|---|---|---|---|---|
| 5x5 | 4 | 7398 | 2 | 0 | 0 |
| 5x5 | 5 | 11628 | 4 | 0 | 0 |
| 5x5 | 6 | 8760 | 5 | 0 | 0 |
| 5x5 | 7 | 2772 | 6 | 0 | 0 |
| 5x5 | 8 | 331 | 6 | 0 | 0 |
| 5x5 | 9 | 4 | 11 | 0 | 0 |
| 6x6 | 4 | 35727 | 2 | 0 | 0 |
| 6x6 | 5 | 91052 | 4 | 0 | 0 |
| 6x6 | 6 | 117660 | 5 | 0 | 0 |
| 6x6 | 7 | 73656 | 6 | 0 | 0 |
| 6x6 | 8 | 21745 | 6 | 0 | 0 |

The 6x6 octagon count 21745 reproduces the published number of
`../quantitative/REPORT.md` exactly, which validates the enumeration.
In every convex set `N = 0`: not a single popular class was found.

### 6.3 Adversarial search (`scripts/convex.py`, Part B)

Random convex lattice polygons (8000 samples in 6x6 ... 12x12) and a hill
climb on `N - max(s,0)` (800 runs, 400 moves each): the best values found were
`N - max(s,0) = -2` (hill climb) and `-3`/`-4` (random), always with `N = 0`.
No violation of `W` was found; the conjecture survived the adversarial search.

### 6.4 Subsets of the listed maximal sets (`scripts/subsets.py`)

Every subset with one or two points fewer than the maximal sets saved in
`../structural_fix/results/maximal_sets.txt` (profiles re-verified):

| source (profile) | subsets | n | k | N | s | W-FALSE | convex |
|---|---|---|---|---|---|---|---|
| 12-point 5-distance (24,15,12,12,3) | 12 | 11 | 5 | 2..3 | 0 | 12 | 0 |
| | 66 | 10 | 5 | 1..2 | 0 | 66 | 0 |
| 13-point 6-distance (24,18,15,12,6,3) | 13 | 12 | 6 | 2..3 | 0 | 13 | 0 |
| | 78 | 11 | 6 | 2 | 1 | 78 | 0 |
| 9-point 4-distance A (16,9,7,4) | 9 | 8 | 4 | 1 | 0 | 9 | 0 |
| | 36 | 7 | 3,4 | 0..1 | 0,1 | 1 | 0 |
| 9-point 4-distance B (15,9,6,6) | 9 | 8 | 4 | 1 | 0 | 9 | 0 |
| | 36 | 7 | 4 | 0..1 | 1 | 0 | 0 |
| 5-point 3-distance (4,4,2) | 5 | 4 | 2,3 | 0 | 0,1 | 0 | 1 |

The maximal sets themselves have collinear triples, and **no W-false subset
is in convex position** (the only convex subset in the table is the square
among the 4-subsets of the 5-point set, and it does not violate W): these are
counterexamples only outside the convex question. In all 264 subsets there is
**no subset with exactly one rare class** and **no subset with a forced lens
profile** `(1,n+1,...,n+1)`.

## 7. The exact obstruction

- **First open rung.** `W` at `s = 1` is: no convex n-gon with `floor(n/2)+1`
  distances has a distance occurring `n+1` or more times. No classification of
  convex n-gons with `floor(n/2)+s` distances exists for `s >= 1` (at `s = 0`
  it is [A63, F95]; for `n = 7`, `f(7) = 1` says every heptagon with at most 4
  distances is regular-inscribed [LIT], which settles `s = 1` there).
- **Missing input.** Proposition 5 and the isosceles data show that no
  multiplicity identity can exclude the saturated profile: what is missing is
  exactly a rigidity theorem for near-maximal k-distance sets (the phrase in
  hypothesis (a)), in convex position.
- **`H2` is not enough.** `m(d_2) <= n` would forbid the saturated profile but
  gives no bound on the number of popular classes; it is **OPEN**.
- **General position.** For non-convex sets `W` is false (grids, `+centre`),
  so the general-position questions (Q1), (Q2) have no route through `W`; they
  remain **OPEN**.

## 8. What is NOT proved

- `W` in convex position, hence `R -> infinity`; `N <= (1-eps)s + C` for any
  `eps > 0`; `f(n) -> infinity`; `f(n) >= 1`.
- The literature inputs are quoted, not reproved here: Hopf-Pannwitz
  `m(D) <= n` [HP34], Altman's `k >= floor(n/2)` and its equality
  classification [A63, F95], the values `g(1..6)` and the finiteness of `g(k)`
  [polynomial method], Vesztergombi's `m(d_2) <= 4n/3` [V87], Guth-Katz
  [GK15], Clemen-Dumitrescu-Liu [CDL25]. My own re-derivation of
  Hopf-Pannwitz is not included.
- The exact searches are finite: convex subsets of the 5x5 grid for `n <= 9`,
  of the 6x6 grid for `n <= 8`; the random and hill-climb searches are not
  exhaustive, and non-lattice convex polygons are not covered.
- The scripts are not formally verified: trust rests on exact integer
  arithmetic, on the reproduced count 21745 of `../quantitative`, and on the
  re-verified saved profiles of `../structural_fix`.

## 9. Files and how to rerun

    cd erdos/132/general_growth
    sh scripts/run_all.sh                       # about 20 s -> results/*.txt
    python3 scripts/convex.py 8 5 300 > results/convex_6x6.txt   # about 2 min

| file | content |
|---|---|
| `scripts/exactlib.py` | exact profiles, hull, window statistics, lattice families |
| `scripts/window.py` | the window identity, the eps-form, saturation, isosceles margins |
| `scripts/families.py` | F1-F5 structured families and isosceles counts |
| `scripts/convex.py` | exhaustive convex enumeration and adversarial search |
| `scripts/subsets.py` | subsets of the listed maximal k-distance sets |
| `scripts/run_all.sh` | runs everything into `results/` and prints CERTIFICATE OK |
| `results/window.txt` | identity checks (2773360 + 8524043 instances), saturated table |
| `results/families.txt` | the family table |
| `results/convex.txt` | the 5x5 exhaustive table and the adversarial search |
| `results/convex_6x6.txt` | the 6x6 exhaustive table (n <= 8) |
| `results/subsets.txt` | the subset table |

---

**One sentence.** The window question reduces to the single inequality
`N <= max(s,0)`: it is proved at the bottom of the window in convex position,
exactly verified in every convex example computed and false without
convexity, but its first open rung `s = 1` is not closed by the pair count, by
the isosceles identity, or by the exact data.
