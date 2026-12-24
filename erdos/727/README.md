# Erdős Problem #727 — computational extension of OEIS A002503

## Claim

We extended the exact list of integers `k >= 2` such that `(k+1)^2 | binom(2k,k)`
(OEIS A002503) from the documented b-file endpoint `k = 90311` (10000 terms) to
`k = 1,000,000`. Result: **116,776** terms total, of which **106,776** are new
(i.e. in `(90311, 10^6]`). First new term `90314`, last new term `999,996`.

This is a partial computational result on Erdős #727 (Balakran's case `k=1` of the
factorial divisibility problem); it does not solve the open problem.

## Definition / offset

OEIS A002503: "Numbers k such that binomial(2k,k) is divisible by (k+1)^2."
Offset `1,1` (first term is `5`). Equivalently `(k+1)^2 | C(2k,k)`. Verified against
the official b-file (10000 terms, last `90311`): our computation reproduces all
10000 terms with 0 mismatches (positive control).

## Method

For each `k` in `[2, 10^6]`:

1. Factor `k+1` via a linear sieve of smallest prime factors (spf) up to `10^6+1`.
2. For every prime `p | (k+1)` with multiplicity `a = v_p(k+1)`, require
   `v_p(C(2k,k)) >= 2a`.
3. `v_p(C(2k,k))` is computed by Legendre's formula
   `v_p(n!) = sum_{i>=1} floor(n/p^i)`, so
   `v_p(C(2k,k)) = v_p((2k)!) - 2 v_p(k!)`.

The C++ implementation uses the equivalent digit-sum form
`v_p(C(2k,k)) = (2*s_p(k) - s_p(2k))/(p-1)` for speed; an independent Python
implementation uses Legendre's formula directly and agrees on all 106,776 new
terms and on a 2,000-term random sample.

Complexity: O(N log log N) sieve + O(N * omega(k+1) * log_p N) checks. Runtime
on this machine: a few seconds for N=10^6.

## Results

- Total terms with `k <= 10^6`: 116,776
- New terms with `90311 < k <= 10^6`: 106,776
- First new term: 90,314
- Last new term: 999,996
- Density ~0.117 in range.
- Full list: `results/all_k.txt` (116,776 lines), `results/new_k.txt` (106,776 lines).

## Reproduction

```sh
cd code
g++ -O2 -std=c++17 -o search search.cpp
./search 1000000 ../results/all_k.txt
python3 ../verify.py
```

`verify.py` independently checks: (a) 10000-term b-file prefix exact match against `results/b002503.txt`,
(b) all new terms via Legendre, (c) 2000-term random sample.

## Novelty / Context

- OEIS A002503 b-file documents 10000 terms ending at 90311:
  https://oeis.org/A002503/b002503.txt
- Problem page (recent developments): https://www.erdosproblems.com/727
  A project (Timony2008) claims a proof for the general k>=2 case, but no
  published computational extension of A002503 beyond 90311 was found in the
  problem page or the OEIS b-file. We found no site working report extending
  this census; our contribution is the first documented extension to 10^6.
- The sequence is known to be infinite (Balakran 1929); this census adds new
  exact terms beyond the documented range.

## Limitations

- Upper bound 10^6 only; no claim beyond it.
- This is a census of solutions, not a proof of infinitude (already known).
- No Lean formalization provided.