# Erdős problem #371 — largest prime factor increases

## Claim

Let P(n) be the largest prime factor of n (with P(1)=1). We computed the
exact count of n ≤ 10^10 such that P(n) < P(n+1), with exact intermediate
counts at every power of ten up to 10^10, reproducing all previously
documented values.

## Exact results

| X | #{n ≤ X : P(n) < P(n+1)} |
|---|---|
| 10 | 7 |
| 10^2 | 53 |
| 10^3 | 511 |
| 10^4 | 5009 |
| 10^5 | 50080 |
| 10^6 | 500149 |
| 10^7 | 4999951 |
| 10^8 | 49997566 |
| 10^9 | 499992458 |
| 10^10 | 4999983167 |

The values up to 10^9 match OEIS A070089 comments (Greathouse, 2015).

## Method

Segmented sieve computing the largest prime factor P(n) for every n in
[2, X+1]. For each prime p ≤ sqrt(X+1), multiples of p in each segment are
divided by p repeatedly and p is recorded as a factor; the remaining cofactor
(if >1) is the largest prime factor. Counts are accumulated streaming, so
memory is O(segment size). Single thread, nice -n 10.

## Reproduction

```
g++ -O2 -std=c++17 code/lpf_sieve.cpp -o code/lpf_sieve
nice -n 10 ./code/lpf_sieve 10000000000 > logs/run_1e10.txt 2>&1
```

## Independent verification

- Reproduced all 1000 documented A070089 terms (b-file) exactly up to 1981.
- Counts at 10^6, 10^7, 10^8, 10^9 match OEIS A070089 comments.
- Random 20000-sample trial-division spot check: 0 mismatches.

## Novelty / Context

OEIS A070089 comments (Greathouse, 2015) document counts up to 10^9:
500149, 4999951, 49997566, 499992458. No documented count at 10^10 was
found on the OEIS page, problem page, or b-file (which lists only 1000 terms
ending at 1981). Erdős #371 problem page mentions no computation beyond.
Teräväinen (2018) proved logarithmic density 1/2.

## Limitations

- Count only; no full list at 10^10 (too large). List provided only up to 2000
  (verification sample).
- Single implementation; independent second sieve not run at 10^10 due to time,
  but random and documented-value checks pass.
