# Erdős #727 / OEIS A002503 — extension to k = 400,000,000 (new range only)

## Claim

Partial computational extension of OEIS A002503: the exact list of integers
k >= 2 with (k+1)^2 | binom(2k,k) is extended from `erdos/727g`
(k <= 300,000,000) to k <= 400,000,000.

- New terms in (300,000,000, 400,000,000]: **12,276,098**.
- First new term: 300,000,005; last new term: 399,999,995.
- Combined total terms up to 400,000,000: 36,948,756 (verified prefix from
  `erdos/727g`) + 12,276,098 = **49,224,854**.
- k = 400,000,000 is not a term (see direct check in verification range).

Prefix k <= 300,000,000 is the already submitted, verified full table in
`erdos/727g` (`results/all_k.txt.gz`). To keep every file below 100 MB, this
package stores only the new range.

## Documented frontier (checked 2026-12-25)

- OEIS A002503 b-file has 10,000 terms ending k = 90311
  (https://oeis.org/A002503 , https://oeis.org/A002503/b002503.txt).
- Prior packages: `erdos/727` (1e6), `727b` (1e7), `727c` (2e7), `727d` (5e7),
  `727e` (1e8), `727f` (2e8), `727g` (3e8).
- Problem: https://www.erdosproblems.com/727

## Method

`code/search.cpp` is the `erdos/727g` program (linear SPF sieve up to N+1,
Legendre-valuation test via digit sums) with an extra optional start argument
`KSTART`, so the loop only runs and outputs k in [KSTART, N]. The sieve and
term test are unchanged.
Run: `nice -n 10 ./code/search 400000000 scratch/new_raw.txt 300000001`,
then `gzip -6`.
Elapsed 73.10 s, max RSS 1,653,184 KB (~1.61 GB), single thread
(`logs/run.log`).

## Results

- `results/new_terms_300m_400m.txt.gz`: 12,276,098 terms, one per line, all
  strictly increasing in (300,000,000, 400,000,000], gzip ~29 MB.
- First: 300,000,005; last: 399,999,995.

## Verification

`verify.py` (`logs/verify.log`, ALL CHECKS PASSED, 41.49 s, 60 MB):
- checks all 12,276,098 new terms are strictly increasing and in range;
- 500 random new terms checked by an independent direct Legendre valuation
  formula: 0 bad;
- 2,000 mixed samples k in (300,000,000, 400,000,000] compared to `is_term(k)`
  from direct factorisation + Legendre valuations: 0 mismatches;
- full window [399,900,000, 399,999,960]: 12,836 terms and 100k positions
  compared: 0 mismatches.

## Limitations

- Census only; no proof beyond 400,000,000.
- Prefix k <= 300,000,000 is not repeated in this package; it is `erdos/727g`.
- Independent verification of the new range is sampling plus one full window,
  not every k.

## Novelty

Extends the exact A002503 term list (OEIS ends at k=90311; our prior packages
to 300,000,000) with 12,276,098 additional terms up to 400,000,000.
