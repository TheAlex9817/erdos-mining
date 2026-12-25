# Erdős problem #1004 / OEIS A079008 — extension to N = 500,000,000 (1004e)

## Claim

Partial computational extension: exact values of A079008(n) for n = 1..691,
extending our prior packages `erdos/1004b` (n=1..489, bound 1e8),
`erdos/1004c` (n=1..573, bound 2e8) and `erdos/1004d` (n=1..577, bound 4e8)
with an exact Euler phi sieve to N = 500,000,000. Maximum run length of
consecutive distinct totient values within k <= 5*10^8 is 691, first attained
at k = 427,197,853.

## Definition

A079008(n) = smallest k such that the n successive Euler totient values
phi(k), phi(k+1), ..., phi(k+n-1) are all distinct.

## Documented frontier

- OEIS A079008: https://oeis.org/A079008 ; b-file n=1..50:
  https://oeis.org/A079008/b079008.txt (a(50) = 4097)
- Prior packages `erdos/1004b` (1e8), `erdos/1004c` (2e8), `erdos/1004d` (4e8).
- No published table beyond the 50-term OEIS b-file was found (checked 2026-12-25).

## Method

Same algorithm as `erdos/1004c/d`:
1. Exact Euler phi sieve to N = 500,000,000 (compact 32-bit array).
2. Sliding-window distinctness scan with hash map over phi values.
3. a(n) = smallest k with run length >= n.

Run: `nice -n 10 python3 code/compute_a079008.py 500000000`
Sieve 776.748 s, scan 1054.558 s (single process, peak RSS ~1.97 GB;
total elapsed 1831.58 s).
83 runs near k = 5*10^8 are truncated by the bound (not used for exact maxima).

## Results

- Full table: `results/a079008_values.tsv` (n = 1..691).
- Record runs: `results/record_runs.tsv` (66 runs; 2 new beyond 4*10^8).
- Max run: `results/max_run.txt` (691 at 427,197,853).
- Summary: `results/summary.json`.

New record runs beyond 4*10^8:

| k | run length |
|---:|---:|
| 427,197,813 | 603 |
| 427,197,853 | 691 |

Selected values: a(577)=371254067 (from 1004d); a(578)=…=a(691)=427197853.

## Independent verification

`independent_verification/verify.py` (`logs/verify.log`, ALL CHECKS PASSED,
4.23 s, 11 MB):
- prefix n = 1..50 vs OEIS b-file: 0 mismatches;
- prefix n = 1..577 vs `erdos/1004d` table: 0 mismatches (577 values);
- monotonicity for n = 1..691: 0 violations;
- direct Euler-phi computation for 33 sample n (prior endpoints, n=578.., max n,
  both new record run values): windows distinct and minimality at k-1
  confirmed, 0 failures;
- every a(n) window fits within N = 5*10^8; table sequential 1..691.

## Limitations

- Results are exact only within the sieve bound N = 5*10^8.
- a(692) and beyond are not resolved by this run.
- No proof of minimality beyond exhaustive scan up to the bound.
- 83 runs near the upper bound are truncated and reported as truncated.

## Files

- `code/compute_a079008.py`
- `results/a079008_values.tsv`, `results/record_runs.tsv`,
  `results/max_run.txt`, `results/summary.json`
- `results/oeis_b079008.txt`, `results/reference_1004d_4e8_values.tsv`
- `independent_verification/verify.py`
- `logs/` (commands, run output, verification log)
- `body.txt`, `manifest.sha256`

## Novelty

Extends the exact A079008 table from our prior 4*10^8 frontier (n=1..577) to
n=1..691 at bound 5*10^8, with two new record runs (427,197,813→603 and
427,197,853→691) and a new maximum run 691. Claim level: partial computational
extension.
