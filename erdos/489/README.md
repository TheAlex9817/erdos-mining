# Erdős #489 — exact finite L(X) for squarefree gaps

## Problem
Erdős #489 (https://www.erdosproblems.com/489): For A={p^2: p prime}, B is the set of
squarefree positive integers. Compute the finite statistic

  L(X) = (1/X) * sum_{b_i < X} (b_{i+1} - b_i)^2

where b_i enumerate the squarefree positive integers (A005117), in increasing order.

Convention used (stated explicitly):
- b_1 = 1 (1 is squarefree).
- Sum is over all b_i strictly less than X (i.e. each gap whose left endpoint b_i < X,
  including the last gap crossing X).
- Denominator is X (not the number of terms).
- L(X) is a dimensionless real number; X is an integer 10^k.

## Known frontier / sources
- OEIS A005117: squarefree numbers.
- OEIS A076259: gaps between squarefree numbers.
- OEIS A349232: decimal expansion of the limit
  lim_{x->oo} (1/x) sum_{s(k+1) <= x} (s(k+1)-s(k))^2 = 2.0407097765... (11 digits).
  Mossinghoff, Oliveira e Silva, Trudgian, "The distribution of k-free numbers",
  Math. Comp. 90 (2021), 907-929 (arXiv:1912.04972).
- Erdős (1951) proved existence of the limit for squarefree numbers.
- Asymptotic density of squarefree numbers = 6/pi^2 = 0.6079271018540269...
- Asymptotic mean gap = pi^2/6 = 1.644934...

No exact finite-X values of L(X) at X=10^k were found in the cited sources or OEIS tables
(searched 2026-12-24). MathMining (mathmining.xyz) listing for #489 could not be
independently verified from a public page; no submission is claimed as known.

## Method
Segmented-bitset sieve of squarefree indicators up to X+1000 (margin to capture the last
gap). For each prime p <= sqrt(X+1000), mark multiples of p^2 as non-squarefree. Then
enumerate squarefree b_i, accumulate squared gaps for b_i < X, plus count, max gap and
gap distribution. C++ with -O2, single thread, bit-packed (1 bit per integer).

Independent verification: second implementation (code/verify_mu.cpp) using the Möbius
function via a linear sieve; agrees at X=1e6 and 1e7. Trial-division Python agrees at
X<=1000. Density agrees with 6/pi^2 to ~1e-8 at X=1e10.

## Results
See results/summary.csv and results/summary.json. Limit (OEIS A349232) = 2.0407097765...

| X | k | Q (sf<=X) | gaps | sumsq | maxgap | L(X) |
|---|---|-----------|------|-------|--------|------|
| 10 | 1 | 7 | 6 | 17 | 3 | 1.700000000000000 |
| 100 | 2 | 61 | 61 | 204 | 4 | 2.040000000000000 |
| 1000 | 3 | 608 | 608 | 2038 | 6 | 2.038000000000000 |
| 10000 | 4 | 6083 | 6083 | 20364 | 6 | 2.036400000000000 |
| 100000 | 5 | 60794 | 60794 | 204128 | 7 | 2.041280000000000 |
| 1000000 | 6 | 607926 | 607926 | 2040726 | 8 | 2.040726000000000 |
| 10000000 | 7 | 6079291 | 6079291 | 20407078 | 10 | 2.040707800000000 |
| 100000000 | 8 | 60792694 | 60792694 | 204071106 | 10 | 2.040711060000000 |
| 1000000000 | 9 | 607927124 | 607927124 | 2040711434 | 12 | 2.040711434000000 |
| 10000000000 | 10 | 6079270942 | 6079270942 | 20407099032 | 12 | 2.040709903200000 |

## Reproduction
```
g++ -O2 -std=c++17 code/sieve.cpp -o code/sieve
./code/sieve 1000000000 results/run_1000000000.txt
./verify.sh
```
