# Erdős problem #1004 / OEIS A079008 — extension to N = 400,000,000 (1004d)

## Claim

Partial computational extension: exact values of A079008(n) for n = 1..577,
extending our prior packages `erdos/1004b` (n = 1..489 at bound 10^8) and
`erdos/1004c` (n = 1..573 at bound 2*10^8) with an exact Euler phi sieve to
N = 400,000,000. Maximum run length of consecutive distinct totient values
within k <= 4*10^8 is 577, first attained at k = 371,254,067.

## Definition

A079008(n) = smallest k such that the n successive Euler totient values
phi(k), phi(k+1), ..., phi(k+n-1) are all distinct.

## Documented frontier

- OEIS A079008: https://oeis.org/A079008
- b-file (n = 1..50): https://oeis.org/A079008/b079008.txt (a(50) = 4097)
- Prior packages `erdos/1004b` (n = 1..489, bound 1e8) and `erdos/1004c`
  (n = 1..573, bound 2e8).
- No published table beyond the 50-term OEIS b-file was found (checked 2026-12-25).

## Method

Same algorithm as `erdos/1004c/code/compute_a079008.py`:
1. Exact Euler phi sieve to N = 400,000,000 (compact 32-bit array).
2. Sliding-window distinctness scan with hash map over phi values.
3. a(n) = smallest k with run length >= n.

Run: `nice -n 10 python3 code/compute_a079008.py 400000000`
Sieve 944.367 s, scan 1379.566 s (single process, peak RSS ~1.57 GB).
100 runs near k = 4*10^8 are truncated by the bound (not used for exact
maxima); no a(n) window extends past 4*10^8.

## Results

- Full table: `results/a079008_values.tsv` (n = 1..577).
- Record runs: `results/record_runs.tsv` (64 runs; 1 new beyond 2*10^8).
- Max run: `results/max_run.txt` (577 at 371,254,067).
- Summary: `results/summary.json`.

New record run beyond 2*10^8:

| k | run length |
|---:|---:|
| 371,254,067 | 577 |

Selected values:

| n | a(n) |
|---:|---:|
| 573 | 167,135,079 |
| 574 | 371,254,067 |
| 575 | 371,254,067 |
| 576 | 371,254,067 |
| 577 | 371,254,067 |

## Independent verification

`independent_verification/verify.py` (`logs/verify.log`, ALL CHECKS PASSED,
3.68 s, 11 MB):
- prefix n = 1..50 vs OEIS b-file: 0 mismatches;
- prefix n = 1..573 vs `erdos/1004c` table: 0 mismatches (573 values);
- monotonicity for n = 1..577: 0 violations;
- direct Euler-phi computation for 26 sample n (prior endpoints, n = 574..577,
  max n, and new record run n values): windows distinct and minimality at k-1
  confirmed, 0 failures;
- every a(n) window fits within N = 4*10^8; table sequential 1..577.

## Limitations

- Results are exact only within the sieve bound N = 400,000,000.
- a(578) and beyond are not resolved by this run.
- No proof of minimality beyond exhaustive scan up to the bound.
- 100 runs near the upper bound are truncated and reported as truncated, not
  as exact maxima.

## Files

- `code/compute_a079008.py` — sieve + sliding scan
- `results/a079008_values.tsv` — full table n = 1..577
- `results/record_runs.tsv` — record runs
- `results/max_run.txt`, `results/summary.json` — summary
- `results/oeis_b079008.txt`, `results/reference_1004c_2e8_values.tsv` — comparison data
- `independent_verification/verify.py` — independent verifier
- `logs/` — commands, run output, verification log
- `body.txt`, `manifest.sha256`

## Novelty

Extends the exact A079008 table from our prior 2*10^8 frontier (n = 1..573)
to n = 1..577 at bound 4*10^8, with one new record run (371,254,067, 577)
and a new maximum run 577. Claim level: partial computational extension.
