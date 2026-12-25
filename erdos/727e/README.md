# Erdős #727 / OEIS A002503 — extension to k = 100,000,000

## Claim

Partial computational extension of OEIS A002503: the exact list of integers
k >= 2 with (k+1)^2 | binom(2k,k) is extended from our previous packages
`erdos/727b` (k <= 10,000,000), `erdos/727c` (k <= 20,000,000) and
`erdos/727d` (k <= 50,000,000) to k <= 100,000,000.

- Total terms up to 100,000,000: 12,290,859.
- New terms in (50,000,000, 100,000,000]: 6,170,584 (first 50000001, last 99999998).
- k = 100,000,000 is not a term.

## Documented frontier (checked 2026-12-25)

- OEIS A002503 b-file has 10,000 terms ending at k = 90311
  (https://oeis.org/A002503 , https://oeis.org/A002503/b002503.txt).
- Prior packages: `erdos/727b` to 10,000,000, `erdos/727c` to 20,000,000,
  `erdos/727d` to 50,000,000.
- Problem: https://www.erdosproblems.com/727

## Method

`code/search.cpp` (g++ -O2 -std=c++17), identical to `erdos/727d`: linear
sieve of SPF up to N+1; for each k factor k+1; for each prime p^a || (k+1)
require v_p(C(2k,k)) >= 2a, with Legendre valuations computed via the
digit-sum form. Single thread, nice 10.
Run: `nice -n 10 ./code/search 100000000 results/all_k_raw.txt`, then
`gzip -6` to `results/all_k.txt.gz`.
Elapsed 70.07 s, max RSS 438,000 KB (`logs/run.log`).

## Verification

`verify.py` (`logs/verify.log`, ALL CHECKS PASSED, 32.93 s, 1.34 GB):
- prefix k <= 50,000,000 matches `erdos/727d/results/all_k.txt` exactly
  (6,120,275 terms, 0 mismatches, `results/reference_727d_50m.txt`);
- first 10,000 terms match OEIS b002503.txt exactly;
- 500 random new terms and 2,000 mixed samples in (5e7, 1e8] checked by
  independent direct Legendre formula: 0 mismatches;
- all terms and non-terms in window [99,900,000, 99,999,960] (10,623 terms)
  checked: 0 mismatches.

## Limitations

- Census only; no proof beyond 100,000,000.
- Independent verification is by sampling and one window, not every single k.

## Novelty

Extends the exact A002503 term list (OEIS ends at k=90311; our prior packages
to 50,000,000) with 6,170,584 additional terms up to 100,000,000.
