# Erdős #663 / OEIS A391668 — exact thresholds for k=6 (Q up to 89)

## The claim (partial)

Let `q(n,k)` be the least prime which does not divide `∏_{i=1}^k (n+i)`, and let
`M_k(Q) = min { n >= 1 : q(n,k) >= Q }`.  Erdős problem #663 asks whether, for
fixed `k >= 2`, `q(n,k) < (1+o(1)) log n`.  This package gives exact values
of `M_6(Q)` for every prime `Q` with `7 <= Q <= 89`, extending the previously
verified `k=6` table (which stopped at `Q = 71`) to `Q = 89`.  The asymptotic
question remains open.

Primary new values:
- `M_6(73) = 2,116,472,707,959`
- `M_6(79) = 17,911,698,289,340`
- `M_6(83) = 45,365,834,148,268`
- `M_6(89) = 791,127,570,388,229`

Full table: `results/k6_thresholds.tsv` (21 rows, `Q = 7..89`).

## Documented frontier and live sources (2026-12-26)

All live checks are recorded with fetch metadata and hashes in
`logs/source_checks.txt`.

- **OEIS A391668** <https://oeis.org/A391668> and b-file
  <https://oeis.org/A391668/b391668.txt>: `T(n,k)` = least prime not dividing
  `∏_{i=1}^k (n+i)`, table read by antidiagonals; b-file has 78 terms
  (fetched 2026-12-26).
- **Problem page** <https://www.erdosproblems.com/663>: statement; last edited
  02 December 2025.
- **Erdős Problem a Day** <https://erdosproblemaday.com/problem/663>: `OPEN`,
  database updated 2025-08-31.  Working report
  <https://erdosproblemaday.com/report/663> gives the CRT reduction and the
  `k=2` enumeration (`R_2(199) = 68979941211663467981891685180356798343731381481900118460455756739438`).
  Submissions on #663: `4n2cif` (k=3/4/5, 2026-12-23), `2csa97`
  (Lean variant, 2026-12-18), `79tv6r` (k=6 through `Q = 71`,
  2026-12-24), all `VERIFIED`.
- **MathMining** <https://mathmining.xyz>: 1712 RAW rows, 889 NOORIG entries;
  problem 663 has three RAW rows (`4n2cif`, `2csa97`, `79tv6r`); none is in
  NOORIG; no `thealex9817` row for 663.  First-ruby condition holds.

## Results

`results/k6_thresholds.tsv`:

| Q | M_6(Q) | q(M,6) | q(M-1,6) |
|---:|---:|---:|---:|
| 7 | 1 | 11 | 7 |
| 11 | 1 | 11 | 7 |
| 13 | 5 | 13 | 11 |
| 17 | 8 | 17 | 7 |
| 19 | 50 | 19 | 7 |
| 23 | 150 | 23 | 13 |
| 29 | 436 | 29 | 13 |
| 31 | 778 | 31 | 7 |
| 37 | 1765 | 37 | 7 |
| 41 | 60604 | 41 | 11 |
| 43 | 324595 | 43 | 31 |
| 47 | 3555106 | 47 | 11 |
| 53 | 14511249 | 53 | 11 |
| 59 | 65209021 | 59 | 13 |
| 61 | 764050702 | 61 | 23 |
| 67 | 23067380269 | 67 | 47 |
| 71 | 134980230500 | 71 | 11 |
| 73 | 2116472707959 | 73 | 7 |
| 79 | 17911698289340 | 79 | 17 |
| 83 | 45365834148268 | 83 | 41 |
| 89 | 791127570388229 | 89 | 23 |

The new rows beyond the published `k=6` table are `Q = 73, 79, 83, 89`.

## Method

`code/census663.c` (C, single thread, `nice -n 10`) computes `M_6(Q)` by the
CRT reduction: for a prime `Q`, primes `p` with `7 <= p < Q` must each divide
one of `n+1..n+6`, giving `6^{pi(Q-1)-3}` allocations; each allocation is a
CRT residue mod `P = ∏ p`.  Meet-in-the-middle splits the primes into two
halves, enumerates all `6^{m/2}` residues in each half, sorts one half, and
uses a successor query for the other half.  This is exhaustive reorganization,
not pruning.  Memory ~946 MB at `Q = 89`; runtime ~114 s at `Q = 89`.

Command:
```sh
gcc -O2 -o code/census663 code/census663.c
nice -n 10 ./code/census663 89
```

## Independent verification

`verify.py` (Python standard library, different implementation) is logged in
`logs/verify.log` and ends `OVERALL: PASS`:

- Direct `q(M,6)` and `q(M-1,6)` checks for all 21 rows.
- Independent Python meet-in-the-middle recompute for `Q <= 79` (all match).
- Direct scan from the definition for `Q <= 31` (all match).
- Negative controls.

For `Q = 83, 89` the Python meet-in-the-middle is infeasible in memory; these
rows are verified by the C implementation plus the `q(M,6) >= Q` and
`q(M-1,6) < Q` checks.

## Limitations

- Only `k = 6`; no `k >= 7` table here.
- No asymptotic result; Erdős #663 remains open.
- `Q > 89` not computed (would require `6^{11}`-sized halves, > 4 GB in this
  meet-in-the-middle).
- No Lean formalization; no human refereeing.

## Package layout

```
663/
  README.md
  body.txt
  code/census663.c, code/census663, code/compute_k6.py
  independent/verify.py
  verify.py
  logs/... (commands, source_checks, census_stdout, verify.log, snapshots)
  results/k6_thresholds.tsv
  manifest.sha256
```
