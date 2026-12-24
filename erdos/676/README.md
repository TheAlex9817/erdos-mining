# Erdős #676 — exhaustive census of non-representable integers up to 10^9

## Claim

An integer n is *representable* if n = a p^2 + b for some prime p, integer a>=1,
0 <= b < p (equivalently some prime p <= sqrt(n) has n mod p^2 < p).
Positive integers n>=1 are non-representable if there is no prime p and integers a>=1, 0<=b<p with n = a p^2 + b.
We computed the exact exhaustive set of non-representable integers up to N = 10^9.

Result: 55,148,281 non-representable positive integers in [1, 10^9]
(55,148,282 if 0 is included; 0 is never representable). The largest non-representable
<= 10^9 is 999,999,998. Counts (positive integers) at checkpoints are listed below.

## Counts (cumulative non-representable <= X)

| X | count in [1,X] | (count in [0,X]) |
|---|---|---|
| 10 | 5 | 6 |
| 100 | 27 | 28 |
| 1,000 | 180 | 181 |
| 10,000 | 1,327 | 1,328 |
| 100,000 | 10,067 | 10,068 |
| 1,000,000 | 83,812 | 83,813 |
| 10,000,000 | 713,451 | 713,452 |
| 100,000,000 | 6,198,851 | 6,198,852 |
| 200,000,000 | 11,961,436 | 11,961,437 |
| 500,000,000 | 28,531,806 | 28,531,807 |
| 1,000,000,000 | 55,148,281 | 55,148,282 |

Largest non-representable <= 10^9: 999,999,998.

## Method

Representable set = union over primes p <= sqrt(N) of intervals
[a p^2, min(N, a p^2 + p - 1)] for a >= 1 with a p^2 <= N.
Marked in a bit array of size N+1 bits (125 MB for 1e9) with word-level
(64-bit) fills for speed. Primes by simple sieve up to sqrt(N).

Code: code/census.cpp (compiled g++ -O2 -march=native).

## Validation

- OEIS A390181 b-file (100000 terms, last 1211719): fetched and all 100000 values
  are a subset of our computed non-representable set for N=2e6; none missing.
  b-file sha256: 89502bbdbdb9f1a2a00117307c1a73a98d509cb20dc535a4751c1debc1d3effa
- Independent simpler program code/verify_simple.cpp (per-integer prime check, no bitset)
  gives identical count for N=1,000,000: 83,813 including 0 (83,812 positive).
- The first 73 OEIS A390181 terms (up to n=209?) and the whole b-file are checked separately; the program also reproduces the brute-force counts for N=10 (5 positive), 100 (27), 1000 (180).

## Modified statistic c_n

c_n = minimal integer c such that n = a p^2 + b with 0 <= b < c p for some prime p, a>=1.
Computed up to 1e7: max c_n = 2 (achieved e.g. n=6), no n requires c>=3 up to 1e7.
Counts: c=1: 9,286,549; c=2: 713,448; undefined (n<4): 4. Code: code/cstat.cpp.

## Novelty / Context

OEIS A390181 documents non-representable integers; its b-file reaches 1,211,719
(100,000 terms). This computation extends the exact census to 10^9, a range
beyond the published b-file. Page discusses Selfridge-Wagstaff preliminary search
and a claim of many exceptions; our census gives exact counts and largest exception
in the new range. We do not claim any asymptotic proof; the representability of
all sufficiently large integers remains open.

Sources:
- https://www.erdosproblems.com/676
- https://oeis.org/A390181

## Reproducibility

```
cd erdos/676
g++ -O2 -march=native -std=c++17 code/census.cpp -o code/census
nice -n 10 ./code/census 1000000000
# independent prefix check:
g++ -O2 -march=native -std=c++17 code/verify_simple.cpp -o code/verify_simple
./code/verify_simple 1000000
```

## Limitations

- Single-threaded C++; run completed within the time budget (all checkpoints emitted).
- Exception list for full 1e9 not stored (55M entries, too large); stored up to 1e7.
- c_n statistic only up to 1e7.
- No asymptotic conclusion.