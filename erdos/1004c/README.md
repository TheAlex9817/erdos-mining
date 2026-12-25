# Erdős problem #1004 / OEIS A079008 — extension to N = 200,000,000 (1004c)

## Claim

Partial computational extension: exact values of A079008(n) for n = 1..573,
extending our prior package `erdos/1004b` (n = 1..489 at bound 10^8) with an
exact Euler phi sieve to N = 200,000,000. Maximum run length of consecutive
distinct totient values within k <= 2*10^8 is 573, first attained at
k = 167,135,079.

## Definition

A079008(n) = smallest k such that the n successive Euler totient values
phi(k), phi(k+1), ..., phi(k+n-1) are all distinct.

## Documented frontier

- OEIS A079008: https://oeis.org/A079008
- b-file (n = 1..50): https://oeis.org/A079008/b079008.txt (a(50) = 4097)
- Prior package `erdos/1004b`: exact n = 1..489, max run 489 at k = 72,730,447
  (bound 10^8). Also submitted earlier as `erdos/1004`.
- No published table beyond the 50-term OEIS b-file was found (checked 2026-12-25).

## Method

Same algorithm as `erdos/1004b/code/compute_a079008.py`:
1. Exact Euler phi sieve to N = 200,000,000 (compact 32-bit array).
2. Sliding-window distinctness scan with hash map over phi values.
3. a(n) = smallest k with run length >= n.

Run: `nice -n 10 python3 code/compute_a079008.py 200000000`
Sieve 271.8 s, scan 439.476 s (single process). 86 runs near k = 2*10^8 are
truncated by the bound (not used for exact maxima); no a(n) window extends
past 2*10^8.

## Results

- Full table: `results/a079008_values.tsv` (n = 1..573).
- Record runs: `results/record_runs.tsv` (63 runs; 4 new beyond 10^8).
- Max run: `results/max_run.txt` (573 at 167,135,079).
- Summary: `results/summary.json`.

New record runs beyond 10^8:

| k | run length |
|---:|---:|
| 106,673,497 | 491 |
| 108,387,730 | 518 |
| 133,180,774 | 533 |
| 167,135,079 | 573 |

Selected values:

| n | a(n) |
|---:|---:|
| 489 | 72,730,447 |
| 490 | 106,673,497 |
| 491 | 106,673,497 |
| 518 | 108,387,730 |
| 533 | 133,180,774 |
| 573 | 167,135,079 |

## Independent verification

`independent_verification/verify.py` (`logs/verify.log`, ALL CHECKS PASSED):
- prefix n = 1..50 vs freshly fetched OEIS b-file: 0 mismatches;
- prefix n = 1..489 vs `erdos/1004b` table: 0 mismatches (489 values);
- monotonicity for n = 1..573: 0 violations;
- direct Euler-phi computation for 17 sample n (including all new records and
  n = 1, 50, 100, 200, 300, 400, 489, 490, 491, 500, 518, 533, 550, 573):
  windows all distinct and minimality at k-1 confirmed, 0 failures;
- every a(n) window fits within N = 2*10^8; table sequential 1..573.

## Limitations

- Results are exact only within the sieve bound N = 200,000,000.
- a(574) and beyond are not resolved by this run.
- No proof of minimality beyond exhaustive scan up to the bound.
- 86 runs near the upper bound are truncated and reported as truncated, not
  as exact maxima.

## Files

- `code/compute_a079008.py` — sieve + sliding scan
- `results/a079008_values.tsv` — full table n = 1..573
- `results/record_runs.tsv` — record runs
- `results/max_run.txt`, `results/summary.json` — summary
- `results/oeis_b079008.txt`, `results/reference_1004b_values.tsv` — comparison data
- `independent_verification/verify.py` — independent verifier
- `logs/` — commands, run output, verification log
- `body.txt`, `manifest.sha256`

## Novelty

Extends the exact A079008 table from our prior 10^8 frontier (n = 1..489) to
n = 1..573 at bound 2*10^8, with 4 new record runs and a new maximum run 573
at k = 167,135,079. Claim level: partial computational extension.
