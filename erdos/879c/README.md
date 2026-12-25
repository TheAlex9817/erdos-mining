# Erdős problem #879 / OEIS A186736 — extension to n = 100,000 (879c)

## Claim

Partial computational extension: exact values of `G(n)` for `n = 50001..100000`,
extending our prior packages `erdos/879` (to 10,000) and `erdos/879b` (to
50,000) and the published OEIS A186736 b-file (2500 terms). New endpoints:
`G(50001) = 123340388`, `G(60000) = 174949682`, `G(75000) = 266312103`,
`G(100000) = 460762887`.

## Definition

For `S ⊆ {1,...,n}` admissible when all distinct elements are pairwise coprime:

`G(n) = max_{admissible S} sum_{a in S} a`.

The value 1 is always included.

## Documented frontier

- Erdős problem #879: https://www.erdosproblems.com/879
- OEIS A186736: https://oeis.org/A186736 (b-file 2500 terms)
- Prior packages: `erdos/879` (n ≤ 10,000), `erdos/879b` (n ≤ 50,000).
- No published table beyond 2500 terms found (checked 2026-12-25).

## Method

Same exact min-cost-flow algorithm as `erdos/879b/code/compute_range.cpp`
(adapted from the OEIS-linked C++ program) using the reduction to numbers
with at most two prime factors. The program prints `n G(n)` for each n in the
range.

Run: `nice -n 10 ./code/compute_range 50001 100000` (output redirected to
`logs/run_stdout.log`, then moved to `results/G_50001_100000.txt`).
Elapsed 876.45 s, max RSS 6884 KB (`logs/compute_time.txt`).

## Results

- `results/G_50001_100000.txt`: 50,000 exact values (n = 50001..100000).
- `results/G_1_100000.txt`: combined table n = 1..100,000 (879b table for
  1..50000 concatenated with the new range).

## Verification

- Prefix n = 1..50,000 vs `erdos/879b/results/G_1_50000.txt`: 0 mismatches
  (50,000 rows); boundary G(50000)=G(50001)=123340388; sequence nondecreasing
  and n sequential 1..100000 (`logs/prefix_check.txt`).
- Independent fast implementation (`code/a186736_fast.cpp`) recomputes 52
  sampled n across 50001..100000 (every 1000 plus 99999, 100000): 0 mismatches
  (`logs/verify_sample_check.txt`).
- Independent exact Python implementation (`code/verify_exact.py`): matches
  the fast C++ solver at n = 100, 200, 500 and validates pairwise coprimality
  of the recovered extremal sets (`logs/verify_exact_check.txt`,
  `ALL_EXACT_CHECKS_PASSED`).

## Limitations

- Computational extension only; no proof of the Erdős asymptotic questions.
- Fast method depends on the published reduction; validated by prefix and
  independent exact/sample checks but not re-proved here.
- Single-threaded, nice 10, max RSS < 7 MB.

## Novelty / Context

- https://www.erdosproblems.com/879
- https://oeis.org/A186736
- Prior `erdos/879` (n ≤ 10,000) and `erdos/879b` (n ≤ 50,000).
- OEIS b-file ends at n = 2500.

New data: exact G(n) for n = 50001..100000 (50,000 values; G(100000) =
460762887), a factor 2 beyond our previous 50,000 frontier and 40x beyond the
OEIS b-file.
