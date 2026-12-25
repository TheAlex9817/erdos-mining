# Erdős #727 / OEIS A002503 — extension to k = 200,000,000

## Claim

Partial computational extension of OEIS A002503: the exact list of integers
k >= 2 with (k+1)^2 | binom(2k,k) is extended from our previous packages
`erdos/727b` (k <= 10,000,000), `erdos/727c` (k <= 20,000,000),
`erdos/727d` (k <= 50,000,000) and `erdos/727e` (k <= 100,000,000) to
k <= 200,000,000.

- Total terms up to 200,000,000: 24,614,850.
- New terms in (100,000,000, 200,000,000]: 12,323,991 (first 100000003,
  last 199999998).
- k = 200,000,000 is not a term ((k+1) = 3 * 66666667).

## Documented frontier (checked 2026-12-25)

- OEIS A002503 b-file has 10,000 terms ending at k = 90311
  (https://oeis.org/A002503 , https://oeis.org/A002503/b002503.txt).
- Prior packages: `erdos/727b` (10M), `erdos/727c` (20M), `erdos/727d` (50M),
  `erdos/727e` (100M).
- Problem: https://www.erdosproblems.com/727

## Method

`code/search.cpp` (g++ -O2 -std=c++17), identical to `erdos/727e`: linear
sieve of SPF up to N+1; for each k factor k+1; for each prime p^a || (k+1)
require v_p(C(2k,k)) >= 2a, with Legendre valuations computed via the
digit-sum form. Single thread, nice 10.
Run: `nice -n 10 ./code/search 200000000 all_k_raw.txt`, then `gzip -6` to
`results/all_k.txt.gz`.
Elapsed 92.48 s, max RSS 828,564 KB (`logs/run.log`).

## Verification

`verify.py` (`logs/verify.log`, ALL CHECKS PASSED, 30.08 s, 62 MB):
- streaming prefix k <= 100,000,000 matches `erdos/727e/results/all_k.txt.gz`
  exactly (12,290,859 terms, 0 mismatches,
  `results/reference_727e_100m.txt.gz`);
- first 10,000 terms match OEIS b002503.txt exactly;
- 500 random new terms and 2,000 mixed samples in (1e8, 2e8] checked by
  independent direct Legendre formula: 0 mismatches;
- all terms and non-terms in window [199,900,000, 199,999,960] (13,006 terms)
  checked: 0 mismatches.

## Limitations

- Census only; no proof beyond 200,000,000.
- Independent verification is by sampling and one window, not every single k.

## Novelty

Extends the exact A002503 term list (OEIS ends at k=90311; our prior packages
to 100,000,000) with 12,323,991 additional terms up to 200,000,000.
