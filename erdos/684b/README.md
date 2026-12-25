# Erdős #684 / OEIS A392019 — exact a(n) table extended to n = 5,000,000

## Claim

We extend the exact table of OEIS A392019 (Erdős #684): a(n) is the least
k (0 <= k <= n) such that, writing C(n,k) = u*v with all prime factors of u
<= k and all prime factors of v > k, we have u > n^2; or 0 if no such k.
New exact values for n = 2,000,001..5,000,000 (3,000,000 new terms), extending
our previous package `erdos/684` (n <= 2,000,000) and OEIS (73 terms, n <= 73).

## Definition and method

For each n, iterate k = 0..n maintaining v_p(C(n,k)) for all primes p <= n via
an SPF sieve (C(n,k+1) = C(n,k)*(n-k)/(k+1)). Let
u(k) = prod_{p <= k} p^{v_p(C(n,k))}; stop at the first k with u(k) > n^2.
Decision uses log(u) against 2 log n with 1e-7 tolerance, with exact capped
integer product (cap n^2+1) near the threshold.

Implementation: `code/compute.cpp` (C++17, -O2, single thread, nice -n 10).
Run: `nice -n 10 ./code/compute 5000000 results/a_n_up_to_5000000.tsv`
Elapsed 30m59.6s, max RSS 120 MB (`logs/run.log`). Output gzip-compressed to
`results/a_n_up_to_5000000.tsv.gz`; lines are `n<TAB>a(n)`.

## Results (n = 1..5,000,000)

- nonzero values: 4,999,982; zeros: 18, exactly at n = 1..9, 11..15, 17, 19, 20, 23.
- maximum a(n) = 114, attained only at n = 1,772,414.
- 38 record maxima (last one at n = 1,772,414); no new record after 2,000,000.
- mean a(n)/ln n over nonzero terms: 3.4410.
- Files: `results/a_n_up_to_5000000.tsv.gz`, `results/stats.txt`,
  `results/records.txt`.

## Verification

`verify/verify_684b.py` (exact Python implementation with Legendre valuations,
independent of the C++ log-threshold path):
- prefix n = 1..2,000,000 vs previous package `erdos/684`: 0 mismatches;
- all 73 OEIS terms (fetched fresh) reproduced: 0 mismatches;
- 247 independent exact samples (n=1..200, 40 random up to 5,000,000, and
  checkpoint n=1000, 5000, 10000, 100000, 1000000, 2000000, 5000000):
  0 mismatches.
Output in `verify/verify.log`.

## Limitations

- Floating log with 1e-7 tolerance is used away from threshold; near-threshold
  cases are decided by exact capped integer arithmetic.
- Values beyond n = 5,000,000 not computed.
- Empirical data only; no proof of the conjectured asymptotic.

## Novelty

New exact values for A392019 at n = 2,000,001..5,000,000 (3,000,000 terms),
extending `erdos/684` (n <= 2,000,000) and OEIS (n <= 73).
