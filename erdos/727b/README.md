# Erdős Problem #727 — computational extension of OEIS A002503 (to 10,000,000)

## Claim

We extended the exact list of integers `k >= 2` such that `(k+1)^2 | binom(2k,k)`
(OEIS A002503) from the documented b-file endpoint `k = 90311` (10,000 terms) to
`k = 10,000,000`. Result: **1,204,911** terms total, of which **1,194,911** are new
relative to the OEIS b-file (`k > 90311`), and **1,088,135** are new relative to the
prior 1,000,000 census. First new term (vs OEIS) `90314`; last term `9,999,994`.

This is a partial computational result on Erdős #727 (Balakran's case `k=1` of the
factorial divisibility problem); it does not solve the open problem.

## Definition / offset

OEIS A002503: "Numbers k such that binomial(2k,k) is divisible by (k+1)^2."
Offset `1,1` (first term is `5`). Equivalently `(k+1)^2 | C(2k,k)`.

## Fresh OEIS check (2026-12-25)

- Sequence page: https://oeis.org/A002503
- b-file: https://oeis.org/A002503/b002503.txt

Observed b-file: 10,000 lines, last line `10000 90311`. No published frontier beyond
`k = 90311` was found on the page or in the b-file.

## Method

For each `k` in `[2, 10,000,000]`:

1. Factor `k+1` via a linear sieve of smallest prime factors (spf) up to `N+1`.
2. For every prime `p | (k+1)` with multiplicity `a = v_p(k+1)`, require
   `v_p(C(2k,k)) >= 2a`.
3. `v_p(C(2k,k))` is computed by Legendre's formula
   `v_p(n!) = sum_{i>=1} floor(n/p^i)`, so
   `v_p(C(2k,k)) = v_p((2k)!) - 2 v_p(k!)`.

The C++ implementation uses the equivalent digit-sum form
`v_p(C(2k,k)) = (2*s_p(k) - s_p(2k))/(p-1)` for speed. An independent Python
implementation uses Legendre's formula directly and agrees on a 500-term random
sample of new terms, 2,000 mixed samples, and all 12,499 terms in the window
`[9,900,000, 10,000,000]`.

Complexity: O(N log log N) sieve + O(N * omega(k+1) * log_p N) checks.
Runtime on this machine: ~3.1s for N=10,000,000 (2 threads not needed; single
thread, ~45 MB RSS).

## Results

- Total terms with `k <= 10,000,000`: 1,204,911
- New terms with `90311 < k <= 10,000,000`: 1,194,911
- New terms with `1,000,000 < k <= 10,000,000`: 1,088,135
- First new term (vs OEIS): 90,314
- First new term (vs 1,000,000 census): 1,000,004
- Last term: 9,999,994
- `k = 10,000,000` is not a term (boundary handled exactly).
- Density ~0.120 in range.
- Full list: `results/all_k.txt` (1,204,911 lines);
  `results/new_k.txt.gz` (1,194,911 lines);
  `results/new_beyond_1e6.txt.gz` (1,088,135 lines).

## Verification

`code/verify.py` independently checks:

1. Terms `<= 1,000,000` match `../727/results/all_k.txt` exactly (0 mismatches).
2. First 10,000 terms match the freshly fetched OEIS b-file exactly (0 mismatches).
3. `new_k.txt.gz` consistent with `all_k.txt` filter (0 mismatches).
4. First and last new terms verified by direct Legendre valuations.
5. 500 random new terms: 0 failures.
6. 2,000 random mixed samples in `(90311, 10^7]`: 0 mismatches.
7. All 12,499 terms in window `[9,900,000, 10,000,000]`: 0 failures; all
   non-terms in that window also correct.
8. Boundary: `is_term(10,000,000)` is False; max listed term is 9,999,994.

Verification log: `logs/verify.log`.

## Reproduction

```sh
cd code
g++ -O2 -std=c++17 -o search search.cpp
./search 10000000 ../results/all_k.txt
python3 ../code/verify.py
```

## Novelty / Context

- OEIS A002503 b-file documents 10,000 terms ending at 90,311.
- Problem page: https://www.erdosproblems.com/727
- This contribution extends the documented census to 10,000,000, adding
  1,194,911 terms beyond the b-file endpoint. We found no published
  computational extension of A002503 beyond 90,311 in the problem page or OEIS.
- The sequence is known to be infinite (Balakran 1929); this census adds new
  exact terms beyond the documented range.

## Limitations

- Upper bound 10,000,000 only; no claim beyond it.
- This is a census of solutions, not a proof of infinitude (already known).
- No Lean formalization provided.
