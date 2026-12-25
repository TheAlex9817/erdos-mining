# Erdős #864 — witnesses for n = 159..200 and diameter exclusion for 22-sets

## Claim

For a set `A ⊆ {1,...,N}`, a representation of a sum is an unordered pair
`a ≤ b`, `a,b ∈ A`; `A` is admissible when at most one integer has more than
one representation as `a+b`.  Let `F(N)` be the maximum size of an admissible
subset of `{1,...,N}` (OEIS A389182).

This package:

1. Re-verifies from the definition explicit witnesses for every
   `N = 159..200`:
   - `F(N) ≥ 20` for `159 ≤ N ≤ 168`;
   - `F(N) ≥ 21` for `169 ≤ N ≤ 191`;
   - `F(N) ≥ 22` for `192 ≤ N ≤ 200`.
   The witnesses are the published 20/21/22-point sets (report 864 and
   Víctor Gómez Estévez's VERIFIED submission `abdjt6`), translated so their
   maximum element is exactly `N`; translation preserves admissibility.
2. Uses the reflected-core reduction and a single-thread exhaustive C search
   (`code/exact_core.c`) to show that no admissible 22-element set has
   diameter `≤ 170`.  Assuming the published VERIFIED exact values
   `F(159)=...=F(168)=20`, `F(169)=21` (Juan Beltran, `xa63rk`,
   2026-12-25), this certifies
   `F(170) = F(171) = 21`, two exact terms beyond the current published
   frontier.

The live OEIS b-file (fetched 2026-12-25 20:37 UTC) has 158 terms
`n = 1..158` ending `a(158) = 20`.  The task text said the b-file ended at
`a(158) = 14`; that is not the live value (`14` is the block
`a(69)=...=a(80)=14`).  The exact table can now be proposed through
`N = 171`:
`159..168 -> 20`, `169..171 -> 21`; for `172..200` only certified lower
bounds are claimed here (upper bounds remain open).

## Method

### Definition-level checker

`verify.py` counts all unordered pairs `a≤b` of each witness directly and
checks: distinct integers in `{1,...,N}`, size, and at most one repeated sum.
It also checks the live b-file hash/anchors, small exhaustive counts
(translation classes for `(m,L)=(5,10),(6,14),(7,20)` equal 65, 72, 211), and
negative controls.

### Reflected-core exact search

For an admissible `m`-set `A` with unique repeated sum `σ`, let
`R = A ∩ (σ-A)` be its reflected core.  If `|R|=r` and `q` counts the
representations of `σ`, the difference-reflection lemma gives
`L ≥ C(m,2)-D`, where `L = max A - min A`, `D=q(q-1)` without midpoint and
`D=(q-1)^2` with midpoint.  For `m=22, L≤170` this leaves only core sizes
`r = 17,18,19,20,21,22` (`r=16` already needs `L≥175`).  Each core is
normalised to `R = B ∪ {T/2?} ∪ (T-B)` with `T = max R`, where `B` is a
Golomb ruler; the search adds reflected pairs while maintaining a bitset of
used pair sums, then adds the `22-r` satellites in increasing order.
`code/exact_core.c` is the C implementation used for the logged run
(provenance in `code/PROVENANCE.md`), compiled with
`gcc -O3 -march=native` and run with `nice -n 10`, one thread.  Its small
cases reproduce the definition-level brute counts (`5 10 -> 65`,
`6 14 -> 72`, `7 20 -> 211`).

### Exact search result (m = 22, diameter ≤ 170)

The production run completed with **TOTAL solutions 0** in 854.2 s
(single thread, `nice -n 10`, RSS about 2 MB), with valid-core counts
(`logs/exact_22_170.log`):

| core r | outliers | D | valid cores | solutions |
|---:|---:|---:|---:|---:|
| 22 | 0 | 110 | 0 | 0 |
| 21 | 1 | 100 | 2 | 0 |
| 20 | 2 | 90 | 3336 | 0 |
| 19 | 3 | 81 | 96539 | 0 |
| 18 | 4 | 72 | 10086974 | 0 |
| 17 | 5 | 64 | 12621027 | 0 |

No admissible 22-element set has diameter at most 170.  Therefore
`F(171) ≤ 21`; the published `F(169)=21` and monotonicity give
`F(170)=F(171)=21`.  The exact extension beyond the published `xa63rk`
result (which stopped at `N=169`) is `N=170,171`.  The full ready-to-submit
exact continuation from the current b-file end `N=158` is `N=159..171`.


## Verification

- `python3 verify.py` — independent definition-level verification of the
  b-file snapshot, all 42 witnesses, small exhaustive counts, negative
  controls, and the exact-search summary.  Log: `logs/verify.log` (ends
  `ALL CHECKS PASSED`).
- `python3 code/greedy_search.py --mode local-max` — every witness is
  locally maximal: no element of `{1,...,N}` can be added while preserving
  admissibility.  Log: `logs/greedy_local_max.log`.
- `python3 code/greedy_search.py --mode random --trials 200 --seed 864` —
  seeded randomised greedy search (weak heuristic; best sizes 15–16, far
  below the verified witnesses, included only as an independent search
  check).  Log: `logs/greedy_random_search.log`.
- Small-case cross-checks of `exact_core`: `logs/verify_small_core.log`
  (65, 72, 211 agree with `verify.py` brute counts).

## Results and proposed extension

- `results/witnesses_159_200.json` — all 42 witnesses with repeated sum and
  provenance.
- `results/table_159_200.csv` — per-`N` lower bound, exact value where
  claimed, status, repeated sum, representation count.
- `results/proposed_b_extension_159_171.txt` — exact values `n=159..171`
  ready for OEIS extension (159..169 published VERIFIED, 170..171 this work).
- `results/lower_bounds_172_200.txt` — certified lower bounds only.
- `results/b389182_published.txt` — fetched live b-file snapshot.
- `results/frontier_snapshot.txt` — URLs, access date, frontier details.
- `results/exact_extension.json` — machine-readable exact-search summary.
- `results/greedy_search_summary.json` — random greedy results.

## Not checked / limitations

- The asymptotic Erdős–Freud question `|A| ≤ (1+o(1)) (2/√3) N^{1/2}`
  is untouched; this is a finite partial result.
- For `N = 172..200` no exact value or upper bound is claimed: only the
  listed lower bounds.  In particular `F(N)` could be larger than the
  witness size for those `N`.
- The diameter-exclusion upper bound `F(171) ≤ 21` rests on one complete
  exhaustive C run (`exact_core.c`, one implementation); it was not re-run
  with a second full independent exhaustive implementation.  Its small
  cases match definition-level brute force, and its algorithm follows the
  published reflected-core method checked against public counts.
- We rely on the published VERIFIED `xa63rk` result `F(159..168)=20`,
  `F(169)=21` for the exact chain before our new `170..171` values; we did
  not recompute the full `xa63rk` search or the uniqueness at `N=169`.
- No exhaustive literature search beyond the URLs listed in
  `results/frontier_snapshot.txt`; MathMining was read from its live page
  snapshot.

## Context (accessed 2026-12-25 UTC)

- OEIS A389182 / b389182.txt: 158 terms ending `a(158)=20`; credits terms
  1..100 Alper Ferudun, 101..117 Kevin Russell, 118..153 Patrick White,
  b-file table 1..158 Chimdindu Denalex Orakwue.
- erdosproblems.com/864: Erdős–Freud problem; asymptotic question open;
  comments cite `teorth/erdosproblems` issue 143 and a `√2` upper bound.
- erdosproblemaday.com/problem/864: OPEN; working report (2026-08-12)
  exact through `N=153`; `abdjt6` (Gómez, VERIFIED 2026-12-21) lower bounds
  `F(169)≥21, F(192)≥22, F(217)≥23, F(232)≥24, F(257)≥25`; `xa63rk`
  (Beltran, VERIFIED 2026-12-25) exact `159..168=20`, `169=21`;
  `91imdj` (Balsa, VERIFIED 2026-12-25) `F(315)≥26` (review notes
  classical construction already gives `F(308)≥26`); rolottr repository
  lower bounds up to `F(763)≥36`.
- mathmining.xyz snapshot: 10 RAW rows for #864; `91imdj` is the only
  NOORIG-flagged submission id among them; no `thealex9817` row for #864.
- Source URLs and SHA-256 hashes are in `logs/frontier_fetch.txt`.
