# Erdős Problem #768 — exact count of the Sylow divisor set to N = 500,000,000 (768b)

## Claim

Let A = { n >= 1 : for every prime p | n there exists a divisor d | n with
d > 1 and d ≡ 1 (mod p) } (with 1 in A vacuously). We report the exact count
|A ∩ [1, N]| for N = 500,000,000, extending our prior package `erdos/768`
(counts at 10^k, k=1..8) and OEIS A352287 (b-file small).

New exact value: **|A ∩ [1, 500,000,000]| = 2,088,002**
(density 0.004176004000). Prior values reproduced: 10^4 -> 570,
10^8 -> 609,700.

## Definition / context

- Problem: https://www.erdosproblems.com/768
- OEIS A352287: numbers k such that for every prime p|k, k has a nontrivial
  divisor d ≡ 1 (mod p); 1 included.
- Prior package `erdos/768`: counts 10, 12, 93, 570, 3276, 18462, 105658,
  609700 for N=10..10^8.
- No published table of exact power-of-ten/large counts found in checked
  sources; 1 is counted as in prior package.

## Method

Same C++ program as `erdos/768/code/count.cpp` (`g++ -O2 -std=c++17 -pthread`):
SPF sieve up to N; for each n factor via SPF, enumerate all divisors, check
for each distinct prime p|n that some divisor d>1 has d ≡ 1 mod p; count with
2 threads, nice 10.
Run: `nice -n 10 ./code/count 500000000 2`
Elapsed 334.81 s, max RSS 1,957,100 KB (~1.87 GB) (`logs/run.log`).

## Results

- `results/count_500m.txt`: `N=500000000 count=2088002 density=0.004176004000`.
- `results/reference_768_counts.txt`: prior counts from `erdos/768`.

## Independent verification

`verify.py` (`logs/verify.log`, ALL CHECKS PASSED):
- C++ count at N=10000 equals independent Python trial-division implementation
  `verify/verify_small.py` count 570;
- C++ count at N=100,000,000 runs and reproduces 609,700 (prior package value);
- new result parsed: N=500,000,000, count 2,088,002 > prior count; density
  0.004176004000;
- 100 random n in (10^8, 5*10^8] passed independent Python predicate check.

## Limitations

- Exact count only for N=5*10^8; no asymptotic claim.
- Prefix reproduced at N=10^8; independent Python predicate check only small
  N and 100 random large samples (no second full 5*10^8 enumeration).

## Novelty

Extends exact count of A352287 up to 5*10^8 from prior 10^8 (609,700) to
2,088,002.
