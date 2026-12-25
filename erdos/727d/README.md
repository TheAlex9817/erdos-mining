# Erdős #727 / OEIS A002503 — extension to k = 50,000,000

## Claim

Partial computational extension of OEIS A002503: the exact list of integers
k >= 2 with (k+1)^2 | binom(2k,k) is extended from our previous packages
`erdos/727b` (k <= 10,000,000) and `erdos/727c` (k <= 20,000,000) to
k <= 50,000,000.

- Total terms up to 50,000,000: 6,120,275.
- New terms in (20,000,000, 50,000,000]: 3,690,273 (first 20000010, last 49999991).
- k = 50,000,000 is not a term.

## Documented frontier (checked 2026-12-25)

- OEIS A002503 b-file has 10,000 terms ending at k = 90311
  (https://oeis.org/A002503 , https://oeis.org/A002503/b002503.txt).
- Prior packages: `erdos/727b` to k = 10,000,000, `erdos/727c` to
  k = 20,000,000.
- Problem: https://www.erdosproblems.com/727

## Method

`code/search.cpp` (g++ -O2 -std=c++17), identical to `erdos/727c`: linear
sieve of SPF up to N+1; for each k factor k+1; for each prime p^a || (k+1)
require v_p(C(2k,k)) >= 2a, with Legendre valuations computed via the
digit-sum form. Single thread, nice 10.
Run: `nice -n 10 ./code/search 50000000 results/all_k.txt`
Elapsed 24.57 s, max RSS 220,820 KB (`logs/run.log`).

## Verification

`verify.py` (`logs/verify.log`, ALL CHECKS PASSED, 15.78 s, 665 MB):
- prefix k <= 20,000,000 matches `erdos/727c/results/all_k.txt` exactly
  (2,430,002 terms, 0 mismatches, `results/reference_727c_20m.txt`);
- first 10,000 terms match OEIS b002503.txt exactly;
- 500 random new terms and 2,000 mixed samples in (2e7, 5e7] checked by
  independent direct Legendre formula: 0 mismatches;
- all terms and non-terms in window [49,900,000, 49,999,960] (12,426 terms)
  checked: 0 mismatches.

## Limitations

- Census only; no proof beyond 50,000,000.
- Independent verification is by sampling and one window, not every single k.

## Novelty

Extends the exact A002503 term list (OEIS ends at k=90311; our prior packages
to 20,000,000) with 3,690,273 additional terms up to 50,000,000.
