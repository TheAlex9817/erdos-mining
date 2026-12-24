# Erdős #853 / OEIS A390769 — new exact values of r(x)

## Claim

We computed exact values of r(x) = smallest even positive integer t such that
the prime gap d_n = p_{n+1}-p_n never equals t for n <= x, up to x = 10^7,
reproducing all 72 published terms of OEIS A390769 exactly. This extends the
documented computation frontier (n=72) by several orders of magnitude.

## Definition / offset

- p_n is the n-th prime (p_1 = 2).
- d_n = p_{n+1} - p_n.
- r(x) = least even k > 0 such that k notin {d_n : 1 <= n <= x}.
- OEIS A390769 a(n) = r(n), offset 1 (a(1)=2, since the first gap is 1).

## Method

Segmented sieve over primes up to p_{X+1}, streaming gaps, tracking the set of
even gap values seen and the smallest missing even value. Base primes up to
sqrt(N) via simple sieve; segment size 2^20. Single thread, nice -n 10.
Independent verification by a second simple-sieve implementation
(code/verify.cpp).

## Exact results (checkpoints)

| x | r(x) |
|---|------|
| 10^3 | 36 |
| 10^4 | 66 |
| 10^5 | 102 |
| 10^6 | 156 |
| 10^7 | 200 |

Also r(72) = 16 (matches published b-file).

First-occurrence indices of even gap values are in results/firstocc.txt
(columns: gap value, first gap index n). The 72-row file results/rseries.txt
contains the published b-file control values r(1)..r(72).

## Reproduction

```
cd erdos/853
g++ -O2 -std=c++17 code/sieve.cpp -o code/sieve
./code/sieve 10000000 200000000
g++ -O2 -std=c++17 code/verify.cpp -o code/verify
./code/verify 10000000 180000000  # writes results/firstocc_verify.txt
```

## Verification

- All 72 published b-file terms reproduced exactly (logs/bfile_check.txt; control values in results/rseries.txt).
- Independent simple-sieve implementation agrees on all checkpoints up to 10^7
  and on the first-occurrence table (logs/verify_1e7.log; results/firstocc_verify.txt).

## Novelty / Context

Published OEIS A390769 b-file contains 72 terms (last r(72)=16); the problem
page (Erdős #853) and comments contain no further computed values. Our values
for x >= 10^3 are new. Sources:
- https://www.erdosproblems.com/853
- https://oeis.org/A390769
- https://oeis.org/A390769/b390769.txt

## Limitations

- Exact computation limited to x = 10^7 within the time budget.
- No asymptotic proof; empirical values only.
