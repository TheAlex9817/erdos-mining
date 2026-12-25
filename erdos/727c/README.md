# Erdős #727 / OEIS A002503 — extension to k = 20,000,000

## Claim

Partial computational extension of OEIS A002503: the exact list of integers
k >= 2 with (k+1)^2 | binom(2k,k) is extended from our previous package
`erdos/727b` (k <= 10,000,000) to k <= 20,000,000.

- Total terms up to 20,000,000: 2,430,002.
- New terms in (10,000,000, 20,000,000]: 1,225,091 (first 10000031, last 19999955).
- k = 20,000,000 is not a term.

## Documented frontier (checked 2026-12-25)

- OEIS A002503 b-file has 10,000 terms ending at k = 90311
  (https://oeis.org/A002503 , https://oeis.org/A002503/b002503.txt).
- Prior package `erdos/727b` goes to k = 10,000,000.
- Problem: https://www.erdosproblems.com/727

## Method

`code/search.cpp` (g++ -O2 -std=c++17): linear sieve of SPF up to N+1; for each
k factor k+1; for each prime p^a || (k+1) require v_p(C(2k,k)) >= 2a, with
Legendre valuations computed via the digit-sum form. Single thread, nice 10.
Run: `nice -n 10 ./code/search 20000000 results/all_k.txt`
Elapsed 7.43 s, max RSS 87 MB (`logs/run.log`).

## Verification

`verify.py` (`logs/verify.log`):
- prefix k <= 10,000,000 matches `erdos/727b/results/all_k.txt` exactly
  (1,204,911 terms, 0 mismatches);
- first 10,000 terms match OEIS b002503.txt exactly;
- 500 random new terms and 2,000 mixed samples in (1e7, 2e7] checked by
  independent direct Legendre formula: 0 mismatches;
- all terms and non-terms in window [19,900,000, 19,999,960] (12,012 terms)
  checked: 0 mismatches.

## Limitations

- Census only; no proof beyond 20,000,000.
- Independent verification is by sampling and one window, not every single k.

## Novelty

Extends the exact A002503 term list (OEIS ends at k=90311; our prior package
to 10,000,000) with 1,225,091 additional terms up to 20,000,000.
