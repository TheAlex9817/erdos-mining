# Erdős Problem #768 — exact counts for the Sylow divisor set

## Claim

Let `A = { n >= 1 : for every prime p | n there exists a divisor d | n with d > 1 and d ≡ 1 (mod p) }` (with `1 ∈ A` vacuously). We report exact values of `|A ∩ [1,N]|` for `N = 10^k`, `k = 1..8`, computed by direct enumeration. The values are in `results/counts.txt`.

## Exact results

| N | |A ∩ [1,N]| | density |
|---|---|---|
| 10 | 1 | 0.100000 |
| 100 | 12 | 0.120000 |
| 1000 | 93 | 0.093000 |
| 10000 | 570 | 0.057000 |
| 100000 | 3276 | 0.032760 |
| 1000000 | 18462 | 0.018462 |
| 10000000 | 105658 | 0.010566 |
| 100000000 | 609700 | 0.006097 |

## Method

- C++ program `code/count.cpp`, compiled with `-O2`.
- Smallest prime factor (SPF) sieve up to N.
- For each `n`, factor via SPF; enumerate all divisors from the prime factorization; for each distinct prime `p | n`, mark `p` satisfied if any divisor `d > 1` has `d % p == 1`; `n ∈ A` iff all primes satisfied.
- 2 threads, `nice -n 10`. Runtime: ~29s for `N = 10^8`.
- Memory: SPF array `int[N+1]` (~400 MB for `10^8`), under 4 GB.

## Independent verification

- Python reference implementation `verify/verify_small.py` (trial division, no SPF) reproduces the C++ count for `N = 10000` (570) and for subranges (e.g. `[9990001, 10000000]` gives 78; `[99999001, 100000000]` gives 6), matching the C++ differences exactly.
- Random 1000-sample cross-check of the divisor condition against a second divisor-enumeration routine (scanning `d ≡ 1 mod p`) agreed on all tested values (small N).

## Novelty / Context

- Problem source: https://www.erdosproblems.com/768
- The set is OEIS A352287 (David Speyer, 2022): "Numbers k such that, for every prime p dividing k, k has a nontrivial divisor which is congruent to 1 (mod p)."
- A recent claimed proof (Eric Li, arXiv:2606.24872, "The Sylow Divisor Condition") proves the asymptotic `A(x)/x = exp(-(c+o(1)) sqrt(log x) log log x)` with `c = 1/(2 sqrt(log 2))`, formalised in Lean 4. Forum discussion: https://www.erdosproblems.com/forum/discuss/768
- We found no published table of exact `|A ∩ [1,10^k]|` values; OEIS A352287 only lists terms up to ~4.4×10^5 (b-file, 10000 terms). Hence these power-of-ten counts extend the documented frontier.
- The counting is exact exhaustive enumeration, not an estimate.

## Limitations

- Counts only up to `10^8`; higher powers not computed in this run.
- No claim about the asymptotic constant beyond citing the referenced proof.
- `1 ∈ A` counted.

## Reproduction

```
g++ -O2 -std=c++17 code/count.cpp -o code/count -pthread
nice -n 10 ./code/count 100000000 2
```
