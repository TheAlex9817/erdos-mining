# Erdős #727 / OEIS A002503 — extension to k = 300,000,000

## Claim

Partial computational extension of OEIS A002503: the exact list of integers
k >= 2 with (k+1)^2 | binom(2k,k) is extended from our previous packages
`erdos/727b`..`erdos/727f` (k <= 200,000,000) to k <= 300,000,000.

- Total terms up to 300,000,000: 36,948,756.
- New terms in (200,000,000, 300,000,000]: 12,333,906 (first 200000002,
  last 299999996).
- k = 300,000,000 is not a term ((k+1) = 300000001).

## Documented frontier (checked 2026-12-25)

- OEIS A002503 b-file has 10,000 terms ending at k = 90311
  (https://oeis.org/A002503 , https://oeis.org/A002503/b002503.txt).
- Prior packages: `erdos/727b` (10M), `727c` (20M), `727d` (50M), `727e`
  (100M), `727f` (200M).
- Problem: https://www.erdosproblems.com/727

## Method

`code/search.cpp` (g++ -O2 -std=c++17), identical to `erdos/727f`: linear
sieve of SPF up to N+1; for each k factor k+1; for each prime p^a || (k+1)
require v_p(C(2k,k)) >= 2a, with Legendre valuations computed via the
digit-sum form. Single thread, nice 10.
Run: `nice -n 10 ./code/search 300000000 all_k_raw.txt`, then `gzip -6` to
`results/all_k.txt.gz`.
Elapsed 119.70 s, max RSS 1,262,880 KB (`logs/run.log`).

## Verification

`verify.py` (`logs/verify.log`, ALL CHECKS PASSED, 39.85 s, 62 MB):
- streaming prefix k <= 200,000,000 matches `erdos/727f/results/all_k.txt.gz`
  exactly (24,614,850 terms, 0 mismatches,
  `results/reference_727f_200m.txt.gz`);
- first 10,000 terms match OEIS b002503.txt exactly;
- 500 random new terms and 2,000 mixed samples in (2e8, 3e8] checked by
  independent direct Legendre formula: 0 mismatches;
- all terms and non-terms in window [299,900,000, 299,999,960] (12,056 terms)
  checked: 0 mismatches.

## Limitations

- Census only; no proof beyond 300,000,000.
- Independent verification is by sampling and one window, not every single k.

## Novelty

Extends the exact A002503 term list (OEIS ends at k=90311; our prior packages
to 200,000,000) with 12,333,906 additional terms up to 300,000,000.
