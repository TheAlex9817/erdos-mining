# Erdős #132: the corrected reduction and the open window

Repair of `../structural/README.md` after the erratum `../structural/ERRATUM.md`
(an external review found that "Theorem A" used an unjustified inequality).
Every claim is tagged:

- **PROVED** (PROBADO): complete argument in this document;
- **EXACT** (EXACTO): checked by exact arithmetic (integers, rationals or
  Q(sqrt 3)) in `scripts/`, output in `results/`, reproducible with
  `sh scripts/run_all.sh`;
- **LITERATURE** (LITERATURA): quoted input, not verified here;
- **CONDITIONAL** (CONDICIONAL): depends on a LITERATURE input;
- **OPEN** (ABIERTO): not known.

## 0. Answer in one paragraph

Exactly one rare class implies only `k <= floor(n/2)` and `n <= g(k)`
(`g(k)` = maximum size of a planar `k`-distance set), i.e. a counterexample must
satisfy `2k <= n <= g(k)`.  With the known values `g(1..6) = 3, 5, 7, 9, 12, 13`
[LITERATURE], the pairs still open for `n <= 13` are exactly

    (10,5), (11,5), (12,6), (13,6).

The pair `(12,5)` -- which the old reduction wrongly excluded, and which is the
FIRST admissible pair with `k < floor(n/2)` -- is excluded here by the
uniqueness of the 12-point 5-distance set [LITERATURE] together with an EXACT
profile computation (section 3).  `n <= 9` is settled.  A proof of
`m(d_2) <= n` for `n >= 6` (which would settle everything) is OPEN, and the
statement is FALSE at `n = 5` (exact example in section 4).

## 1. The corrected reduction (Theorem A')

### Setup

`A` is a finite set of `n >= 3` points in the plane; the realised distances are
`d_1 < ... < d_k = D` (`D` the diameter), `m_s` is the number of pairs at
distance `d_s`, `m_D = m_k`.  A class is **rare** when `1 <= m_s <= n`.  `g(k)`
is the maximum size of a planar `k`-distance set.

### The five steps, each with its exact hypothesis

**S1. [LITERATURE: Hopf-Pannwitz 1934]** `m_D <= n`.  Hence the diameter class
is rare.

**S2. [PROVED, from S1 and the definition]** If `A` has exactly one rare class,
that class is `D`, and every other class is popular: `m_s >= n+1` for `s < k`.

**S3. [PROVED, from S2 and `m_D >= 1`]**

    C(n,2) = m_D + sum_{s<k} m_s >= 1 + (k-1)(n+1).

Since `C(n,2) - 1 = (n-2)(n+1)/2` exactly, this is equivalent to `k <= n/2`,
i.e. `k <= floor(n/2)`.

Note which bound is used: `m_D >= 1`, a LOWER bound.  No upper bound on a
popular class is used -- and none exists: popularity only gives `m_s >= n+1`.

**S4. [PROVED, definition of g]** `n <= g(k)`.

**S5. [PROVED, S3 + S4]** A counterexample satisfies `2k <= n <= g(k)`.

### The error, exactly

The old Theorem A derived `k >= n/2` from `C(n,2) <= n + (k-1)(n+1)`.  That
inequality needs `m_D = n`, whereas Hopf-Pannwitz gives only `m_D <= n`.  It is
false in general: at `(n,k) = (12,5)`, `C(12,2) = 66` but `12 + 4*13 = 64`.
The pair `(12,5)` satisfies every correct necessary condition
(`5 <= 6` and `12 <= g(5) = 12` [LITERATURE]), so the old reduction discarded
it wrongly.  EXACT: `scripts/reduction.py`, section G.

What is true: `k <= floor(n/2)`.  What is NOT known: `k >= floor(n/2)`.

### Profiles that ARE forced

**P1. [PROVED]** `n = 2k`: `1 + (k-1)(n+1) = 1 + (k-1)(2k+1) = k(2k-1) = C(n,2)`,
so every inequality of S3 is an equality: `m_D = 1` and every other class has
exactly `n+1` pairs.  The profile is forced:

    (1, n+1, ..., n+1).

**P2. [PROVED]** `n = 2k+1`: `m_D = C(n,2) - sum_{s<k} m_s <= k+2 = (n+3)/2`;
if `m_D = (n+3)/2` then every other class is exactly `n+1`.

**P3. [PROVED/EXACT]** If `k < floor(n/2)` nothing is forced:
`m_D` can be as large as `n` (`scripts/reduction.py`, section F).  For example
`(11,5)` has 27 admissible profiles, `(12,5)` has 192 and `(13,6)` has 42
(`results/reduction.txt`).

## 2. Which (n,k) remain open

A pair `(n,k)` is **admissible** when `2k <= n <= g(k)`; by S5 every
counterexample is admissible.  `g(k)` is known exactly only for `k <= 6`:

| k | g(k) | source |
|---|---|---|
| 1..4 | 3, 5, 7, 9 | regular (2k+1)-gons; Erdős-Fishburn 1996 [LITERATURE] |
| 5 | 12 | Erdős-Fishburn 1996; uniqueness Shinohara 2008 [LITERATURE] |
| 6 | 13 | Erdős-Fishburn conjecture, proved by Wei 2012 [LITERATURE] |

(tabulated in OEIS A131628).  Additionally [EXACT]: `g(k) >= 2k+1` for every
`k` (regular `(2k+1)`-gon), and `g(k) >= m^2` for every `m x m` grid with
`k(m)` distinct squared distances -- the first grid that beats the polygon is
`m = 12`: `g(70) >= 144 > 141`.  Upper bound [LITERATURE, polynomial method]:
`g(k) <= C(k+2,2)`.

Consequently, for `k <= 6` the admissible `n` are exactly

    k=1: {2,3}   k=2: {4,5}   k=3: {6,7}   k=4: {8,9}
    k=5: {10,11,12}            k=6: {12,13}

and for `k >= 7`: `n` in `[2k, g(k)]` with `2k+1 <= g(k) <= C(k+2,2)`, so at
least `n = 2k` and `2k+1` and possibly more; `g(7)` is not known
(`15 <= g(7) <= 36`).

Status for `n <= 13` (one pair per entry unless listed):

| n | admissible k | status |
|---|---|---|
| 3 | 1 | COUNTEREXAMPLE: equilateral triangle [EXACT] |
| 4 | 2 | COUNTEREXAMPLE: two equilateral triangles glued on an edge [EXACT] |
| 5 | 2 | no counterexample [LITERATURE: Erdős-Fishburn] |
| 6 | 3 | no counterexample [LITERATURE: Erdős-Fishburn] |
| 7 | 3 | no counterexample [LITERATURE: two independent notes, 2026] |
| 8 | 4 | no counterexample [../n8 search, CONDITIONAL on g(3)=7] |
| 9 | 4 | no counterexample [../n9 search, CONDITIONAL on g(3)=7] |
| 10 | 5 | **OPEN** |
| 11 | 5 | **OPEN** |
| 12 | 5, 6 | (12,5) excluded in section 3; (12,6) **OPEN** |
| 13 | 6 | **OPEN** |

For `k >= 7` the exact interval is not known: `n = 2k` and `2k+1` are always
admissible [EXACT], `n > C(k+2,2)` is impossible [LITERATURE], and the band
in between is undetermined until `g(k)` is known.  `scripts/pairs.py` prints
the full table; for `n <= 60` it finds 59 definitely admissible pairs and 485
undetermined ones.

## 3. Attack: rigidity at n = g(k) -- (12,5) is excluded

**[CONDITIONAL on LITERATURE]** Any 12-point 5-distance set is a *maximum*
5-distance set (`g(5) = 12`) and hence, by Shinohara's uniqueness theorem,
similar to the unique one.  The exact search in the triangular-lattice patch
of radius 2 finds 12-point 5-distance subsets whose profile, in increasing
order of distance, is

    24, 15, 12, 12, 3

so the unique maximum has **three** rare classes (`12, 12, 3`), not one.
Hence no counterexample with `(n,k) = (12,5)`.

**[EXACT]** The configuration found is the triangular-lattice set with rows of
`2, 3, 4, 3` points (coordinates in `results/maximal_sets.txt`); it matches the
sketch in OEIS A131628 (`results/sketch-1.png`).  The radius-3 patch gives the
same profile.

Positive controls of the search [EXACT]: `(n,k) = (5,3)` in the 4x4 grid finds
the 5-point 3-distance sets with profile `[2,4,4]` (every class rare); and
`(n,k) = (9,4)` finds profiles `[4,7,9,16]` and `[6,6,9,15]` -- both with three
rare classes, consistent with `n = 9` being settled.

`(13,6)`: `n = g(6) = 13`, but 13-point 6-distance sets are NOT unique -- the
regular 13-gon has six rare classes, the 12-gon plus centre five, and the
triangular-lattice example found here three [EXACT] -- and no classification is
available: **OPEN**.

## 4. Attack: the second largest distance

**H2(n0):** every planar set with `n >= n0` points satisfies `m(d_2) <= n`,
where `d_2` is the second largest distance.

If H2(5) were true, no counterexample with `n >= 5` could exist: `d_2` is
realised (`m >= 1`), `d_2 != D`, so it would be a second rare class.
[PROVED conditional implication]

**H2(5) is FALSE [EXACT].**  The 5 points

    A=(0,0), B=(1,0), C=(1/2, sqrt3/2), B'=(sqrt3/2, 1/2), C'=(0,1)

have squared-distance classes, in increasing order,

    2 - sqrt3 : 3 pairs,    1 : 6 pairs,    2 : 1 pair,

so `d_2 = 1` has `6 > 5` pairs (the set still has two rare classes: 3 and 1).
It is two equilateral triangles sharing a vertex; the `n = 4` counterexample is
two sharing an edge, with `m(d_2) = 5 > 4`.
`scripts/second_distance.py`, section A.

Known bound [LITERATURE]: in convex position `m(d_2) <= 4n/3`
(Vesztergombi 1987) -- not enough to conclude `<= n`.

Exact evidence for H2(`n >= 6`) [EXACT]: H2 holds (often with equality) for
regular N-gons (`N <= 200`, `m(d_2) = N = n`) and their centres, for all
`m x m` grids (`m <= 25`), rectangles up to 6x10, triangular patches up to
`r = 6`, and for every 4..7-point subset of the 4x4 grid and every 5..6-point
subset of the 5x5 grid and of the radius-2 triangular patch (hundreds of
thousands of subsets, no failure).  In a counterexample with `n` even the
forced profile P1 gives `m(d_2) = n+1`, so H2 is exactly sharp.

**H2(n >= 6) is OPEN.**  If proved it would settle every `n >= 6`; `n = 5` is
already known [LITERATURE].

## 5. Attack: small k

- `k <= 2`: settled [EXACT in `../structural`, LITERATURE].
- `k = 3`: admissible `n = 6, 7`.  `n = 6`: no counterexample [EXACT,
  `../structural_even`].  `n = 7`: no counterexample [LITERATURE, `../n7`].
- `k = 4`: admissible `n = 8, 9`.  Both settled: `n = 8` [`../n8`,
  CONDITIONAL on `g(3) = 7`], `n = 9` [`../n9`, CONDITIONAL on `g(3) = 7`].
- `k = 5`: admissible `n = 10, 11, 12`.  `(12,5)` excluded (section 3);
  `(10,5)` and `(11,5)` **OPEN**.  At `(10,5)` the profile is the forced even
  one `(1,11,11,11,11)`; at `(11,5)` there are 27 admissible profiles
  [EXACT, `results/reduction.txt`].
- `k = 6`: admissible `n = 12, 13`.  Both **OPEN**: at `(12,6)` the profile is
  forced, `(1,13,13,13,13,13)`; at `(13,6)` there are 42 admissible profiles.

## 6. What is NOT proved

- No counterexample for any `n >= 10`: **OPEN** (`n <= 9` is settled).
- `g(k)` for `k >= 7`: unknown; only `2k+1 <= g(k) <= C(k+2,2)`.
- H2(`n >= 6`): **OPEN**.
- `g(1..6)` and Shinohara's uniqueness are LITERATURE inputs, not verified
  here.  The exclusion of `(12,5)` is CONDITIONAL on them; the profile
  computation itself is EXACT.
- The lattice sweeps are exhaustive only for the lattice patches searched.
  Planar `k`-distance sets need not be lattice subsets, so "none found" is
  evidence, not proof.
- Hopf-Pannwitz, the polynomial-method bound and the results for `n <= 9` are
  quoted, not reproved.

## 7. Certificates

    cd erdos/132/structural_fix
    sh scripts/run_all.sh        # everything, writes results/*.txt (seconds)

All scripts are pure Python 3, standard library only, no floating point.

| file | content |
|---|---|
| `scripts/reduction.py` | exact arithmetic of the corrected reduction; refutes the old step |
| `scripts/pairs.py` | admissible `(n,k)` from `2k <= n <= g(k)`, `g` known for `k <= 6` |
| `scripts/second_distance.py` | exact Q(sqrt 3) controls and lattice families for H2 |
| `scripts/maximal_sets.py` | exact DFS for `g(k)`-point `k`-distance sets in lattices |
| `scripts/twelve_point.py` | the unique 12-point 5-distance set: profile and subsets |
| `scripts/sweep_window.py` | profile sweep for the open pairs at small `n` (evidence) |
| `scripts/run_all.sh` | runs all of the above |

Saved outputs: `results/reduction.txt`, `pairs.txt`, `second_distance.txt`,
`maximal_sets.txt`, `twelve_point.txt`, `sweep_window.txt`.
`results/a131628.pdf` and `results/sketch-1.png` are the OEIS A131628 sketch
of the 12-point configuration (downloaded; rendered with `pdftoppm`).

---

**One sentence.** The corrected reduction leaves the admissible pairs
`2k <= n <= g(k)` -- for `n <= 13` exactly `(10,5), (11,5), (12,6), (13,6)` --
and among the new ones `(12,5)` is excluded by maximality/uniqueness, while
`m(d_2) <= n` fails at `n = 5` and remains open for `n >= 6`.
