# Erdős #684 — exact a(n) table (extended)

## Claim

We compute the OEIS A392019 sequence a(n) (Erdős #684) for n = 1..2,000,000:
a(n) is the least k (0<=k<=n) such that, writing C(n,k)=u*v with primes
dividing u <= k and primes dividing v > k, we have u > n^2; or 0 if no such k.

## Definition and offset

OEIS A392019 offset "1,10": terms indexed by n>=1; first nonzero term a(10)=7.
Our table `results/a_n_up_to_2000000.tsv` has lines "n a(n)" for n=1..2,000,000.

## Method

For each n, iterate k=0..n, maintaining v_p(C(n,k)) for primes p<=n via SPF sieve:
C(n,k+1)=C(n,k)*(n-k)/(k+1). u(k)=prod_{p<=k} p^{v_p(C(n,k))}.
Decision uses log(u) compared to 2 log n with 1e-7 tolerance; near-threshold
cases decided by exact integer product capped at n^2+1. Stop at first k with u>n^2.

Implementation: `code/compute.cpp` (C++, -O2). Run:
```
g++ -O2 -std=c++17 code/compute.cpp -o code/compute
nice -n 10 ./code/compute 2000000 results/a_n_up_to_2000000.tsv
```

## Results

- N=2,000,000 terms; nonzero=1,999,982; zeros=18 (n=1..9,11..15,17,19,20,23).
- max a(n)=114 (at n=1,772,414).
- 38 record maxima; last records: (627623,104),(899246,107),(899247,108),(1565614,109),(1772414,114).
- Typical a(n)/ln n ~3.3; record ratios up to ~7.99 (n=397,231, a=103).
- Full statistics: `results/stats.txt`, records: `results/records.txt`.

## Independent verification

- All 73 OEIS terms (n=1..73) reproduced exactly: `verify/oeis_check.log`.
- Independent exact Python implementation (math.comb-style valuation via SPF)
  agrees on n=1..500 and 50 random n in 501..10000: `verify/independent_sample.log`.

## Novelty / Context

OEIS A392019 contains 73 terms (n<=73) as of 2026-05-22. Published bounds:
f(n) << (log n)^2 and infinitely many n with f(n) >= (1/2-o(1)) log n;
heuristic f(n) ~ 2 log n. Our table extends exact values to n=2,000,000,
providing new nonzero a(n) for n>73, zeros count, record maxima, and empirical
ratios. No claim of new proof; computation extends the known exact census.

## Limitations

- Computation uses floating log with 1e-7 tolerance plus exact capped integer
  check near threshold; independently verified on samples.
- Single-threaded C++ (nice -n 10); no OMP parallelism actually used.
- Values are empirical; heuristic asymptotic not settled by finite data.
