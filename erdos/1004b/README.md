# Erdős problem #1004 / OEIS A079008 — computational extension (1004b)

## Claim

Partial computational extension: exact values of A079008(n) for n = 1..489,
extending the published OEIS table from 50 terms, with an exact Euler phi
sieve to N = 100,000,000. Maximum run length of consecutive distinct
totient values within k <= 10^8 is 489, first attained at k = 72,730,447.
No published table beyond 50 terms was found (checked 2026-12-25/26).

## Definition

A079008(n) = smallest k such that the n successive Euler totient values
phi(k), phi(k+1), ..., phi(k+n-1) are all distinct.

## Documented frontier

- OEIS A079008: https://oeis.org/A079008
- b-file (n = 1..50): https://oeis.org/A079008/b079008.txt
  - a(50) = 4097 (checked 2026-12-25).
- Related: A079007 (prime gaps distinctness), A079009 (2^n successive phi distinct).
- No larger published table found beyond the 50-term b-file.

## Method

1. Exact Euler phi sieve up to N = 100,000,000 (compact 32-bit array).
2. Sliding-window distinctness scan using a hash map of values, producing
   run length (number of consecutive distinct phi values) starting at each k.
3. For each n, a(n) = smallest k with run length >= n (linear scan from k=1).
4. Run time: sieve ~207.6s, scan ~331.3s (nice 10, single process).
   Maximum run length within bound = 489 at k = 72,730,447 (exact, not
   truncated by the sieve end).
   43 runs near k = 10^8 are truncated by the bound (not used for exact
   maxima); no a(n) window extends past 10^8.

## Results

- Full table: results/a079008_values.tsv (n = 1..489).
- New record runs: results/record_runs.tsv (40 records beyond the 10^7 frontier).
- Max run: results/max_run.txt.
- Summary: results/summary.json.

Selected new values:

| n | a(n) |
|---|------|
| 100 | 64175 |
| 200 | 175327 |
| 300 | 35656492 |
| 400 | 64262606 |
| 489 | 72730447 |

## Independent verification

- Prefix n = 1..50 compared to freshly fetched OEIS b-file: 0 mismatches.
- Prefix n = 51..100 compared to the prior 10^7 package: 0 mismatches.
- Monotonicity: a(n) non-decreasing for n = 1..489 (0 violations).
- Sample windows (n in {1,2,10,50,51,100,200,300,489}) verified by direct
  Euler totient computation: all distinct; minimality checked (window starting
  k-1 is not all distinct). 0 failures.
- Max run witness k = 72,730,447, n = 489 verified by direct phi.
- Boundary check: 0 a(n) windows extend past 10^8.

## Limitations

- Results are exact only within the sieve bound N = 100,000,000.
- a(490) and beyond are not resolved by this run.
- No proof of minimality beyond exhaustive scan up to the bound.
- 43 runs near the upper bound are truncated by the sieve end and are
  reported as truncated, not as exact maxima.

## Novelty statement

This extends the OEIS A079008 table from 50 to 489 using an exact phi sieve
and sliding-window scan, with independent direct-phi verification. Claim
level: partial (computational extension).

## Files

- code/compute_a079008.py — sieve + sliding scan
- results/a079008_values.tsv — full table n = 1..489
- results/record_runs.tsv — new record runs
- results/max_run.txt — max run witness
- results/summary.json — run summary
- results/oeis_b079008.txt — freshly fetched OEIS b-file
- independent_verification/verify.py — verification script
- logs/compute_stdout.txt, logs/compute_stderr.txt, logs/verify.log — run logs
- body.txt — submission text
- manifest.sha256 — file manifest