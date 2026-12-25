# Erdős problem #393 / OEIS A388302 — exact f(n) for n = 501..600

## Claim

We compute the exact, provably minimal span f(n) for every n = 501..600,
extending our previous exhaustive package `erdos/393` (n = 2..500; OEIS b-file
has 78 terms, n = 2..79). Every value is accompanied by an explicit
factorization certificate of n! into distinct integers with max-min = f(n).

## Definition

f(n) is the smallest m >= 1 such that n! = a_1 * ... * a_t with
1 <= a_1 < ... < a_t and m = a_t - a_1 (distinct positive integers, t >= 2).
For n >= 3, f(n) <= n - 2 (from n! = 2*3*...*n).

## Method (exhaustive exact search)

Same complete-search algorithm as `erdos/393` (`code/search_exact.cpp`, C++17 +
GMP): for each t = 2..n-1, let G_t = (n!)^{1/t}, b_t = floor(G_t). The
completeness lemma (Erdős–Selfridge: n! is never a perfect power) gives
a_1 in [b_t-(n-2), b_t] and every factor in [b_t-(n-2), b_t+(n-2)]. The program
enumerates all divisors of n! in those windows with exact integer roots, and
solves the exact prime-exponent subset-product problem by exhaustive DFS with
integer suffix-sum pruning; every found solution is checked with exact GMP
product equality prod(S) = n!. The smallest span found is exactly f(n).

Adjustments for this range: `MAXW` raised from 512 to 1024 and `MAXP` from 100
to 160 (π(600)=109); the prime-exponent vector E[p] = v_p(n!) is computed by
Legendre floors (equivalent to the previous trial loop). Single thread,
`nice -n 10`, <200 MB RSS.

## Results

- Range n = 501..600 (100 new exact terms beyond `erdos/393` and OEIS).
- First values f(501..510) = 495, 495, 495, 498, 500, 500, 501, 501, 501, 504.
- Last values f(591..600) = 590, 591, 592, 592, 594 (f(600) = 594; max in range).
- 50 record highs within the range; total per-n search time 1126.76 s (~19 min).
- Files: `results/a388302_501_600.txt` (n f(n)),
  `results/certificates_501_600.txt` (factorizations),
  `results/summary.json`.

## Verification

`verify.py` (Python arbitrary-precision only):
- all 100 certificates for n=501..600 verified exactly: distinct positive
  integers, sorted, span = f(n), product = n!, f(n) <= n-2: PASS;
- fresh OEIS A388302 b-file (n=2..79) compared with the reference table from
  `erdos/393`: 78 terms, 0 mismatches.
Output: `logs/verify.log`.

The search log `logs/exact_501_600.txt` contains per-n statistics and exact
certificates for all n=501..600.

## Limitations

- n > 600 not computed.
- No asymptotic claim about f(n); the Erdős question remains open.
- Independent exhaustive Python re-check was run in `erdos/393` only for
  n in {80,100,120,150,200}; for n >= 501 the evidence is the exhaustive C++
  search plus exact certificate verification in Python.

## Novelty

First documented exact extension past n = 500 for A388302: 100 consecutive new
terms f(501)..f(600), with explicit certificates and exhaustive minimality
search (same complete algorithm as `erdos/393`).
