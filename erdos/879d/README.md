# Erdős problem #879 / OEIS A186736 — extension to n = 200,000 (879d)

## Claim

Partial computational extension: exact values of `G(n)` for `n = 100001..200000`,
extending our prior packages `erdos/879` (to 10,000), `erdos/879b` (to 50,000)
and `erdos/879c` (to 100,000) and the published OEIS A186736 b-file (2500
terms). New endpoints: `G(100001) = 460762887`, `G(200000) = 1726545007`.

## Definition

For `S ⊆ {1,...,n}` admissible when all distinct elements are pairwise coprime:

`G(n) = max_{admissible S} sum_{a in S} a`.

The value 1 is always included.

## Documented frontier

- Erdős problem #879: https://www.erdosproblems.com/879
- OEIS A186736: https://oeis.org/A186736 (b-file 2500 terms)
- Prior packages: `erdos/879` (n ≤ 10,000), `erdos/879b` (n ≤ 50,000),
  `erdos/879c` (n ≤ 100,000).
- No published table beyond 2500 terms found (checked 2026-12-25).

## Method

Same exact min-cost-flow algorithm as `erdos/879c/code/compute_range.cpp`
(adapted from the OEIS-linked C++ program) using the reduction to numbers
with at most two prime factors. The program prints `n G(n)` for each n in the
range; single thread, nice 10.
Run: `nice -n 10 ./code/compute_range 100001 200000 > results/G_100001_200000.txt`
Elapsed 5200.74 s (86.7 min), max RSS 9,888 KB (`logs/run_stderr.log`).

## Results

- `results/G_100001_200000.txt`: 100,000 exact values (1.7 MB).
- `results/reference_879c_1_100000.txt`: prior full table n=1..100000 (879c).
- Endpoints: G(100001)=460762887, G(100002)=460762887, G(100003)=460862890,
  G(199999)=1726545007, G(200000)=1726545007.

## Verification

- `code/verify_sample.py` (`logs/verify.log`): 102 sampled n (100001, 102001,
  ..., 199001 plus 199999, 200000) recomputed with a separately compiled
  independent implementation `code/a186736_fast.cpp`: 0 mismatches.
- `code/verify_exact.py`: OEIS examples n=30 (set sum 193) and n=51 (sum 453)
  pairwise coprime; direct Python exact search matches for n ≤ 500 and
  cross-checks fast C++ at n=100, 200, 500: ALL_EXACT_CHECKS_PASSED.
- `code/verify_sets.py`: explicit extremal sets checked for pairwise
  coprimality and sum for n ≤ 500: ALL_SET_CHECKS_PASSED.
- Boundary/continuity (`logs/boundary_and_prefix.log`): reference G(100000) =
  460762887 equals independent fast(100000) and equals new G(100001);
  monotonic nondecreasing over 100001..200000 with 0 violations;
  `CONTINUITY_AND_MONOTONIC_OK`.

## Limitations

- Single-threaded computation; no proof of the Erdős asymptotic statements.
- Independent verification is by sampled independent recomputation (102
  points including both endpoints), exact checks up to 500, boundary
  continuity and monotonicity — not every n in 100001..200000.

## Novelty

The values for n=100001..200000 are not in the accessible published OEIS
table (2500 terms) nor in our prior packages (to 100,000). This is a
computational extension only, not a proof.
