# Erdős #1061 — computational extension (cumulative S(x))

## Claim

For

S(x) = #{(a,b) in N^2 : a+b <= x, sigma(a)+sigma(b)=sigma(a+b)},

ordered pairs, we extend exact computation to x = 5,000,000. New exact values:

- S(3000000) = 33678326
- S(4000000) = 47669348
- S(5000000) = 62398158

Previously known (re-verified here, 0 mismatches): S(10)=8, S(100)=74, S(1000)=1620, S(10000)=30012, S(100000)=529922, S(1000000)=8887844, S(2000000)=20617696.

Per-n counts (A110177-style) up to 5,000,000 in `results/cnt_5000000.txt` (line n = count of ordered pairs with a+b=n).

## Exact definition and sources

- Problem: https://www.erdosproblems.com/1061
- OEIS A110177 (per-n counts): https://oeis.org/A110177
- Li 2026: https://arxiv.org/abs/2606.25849

## Documented frontier (checked 2026-12-25)

- erdosproblems.com/1061: status open; Li 2026 proves S(x) >> x(log x)^C for all C>0.
- OEIS A110177: per-n counts only up to n=16384 (Karttunen table); no cumulative S(10^k) published.
- Our earlier package (erdos/1061) extends the table to x = 2,000,000; no published exact cumulative values beyond that found in checked sources.

## Method

1. Sieve sigma(n) for n<=X in O(X log X).
2. For each n, count a with 1<=a<n/2 satisfying sigma(a)+sigma(n-a)=sigma(n), multiply by 2; handle a=n/2 (none occur) and sum over n<=X.
3. Parallelized over n with 2 threads (OpenMP), run with nice -n 10.

Code: `code/count.cpp`. Reproduce: `g++ -O3 -march=native -fopenmp code/count.cpp -o code/count && nice -n 10 ./code/count 5000000 2`

Run log: `logs/run_5e6.log`.

## Verification

- Prefix x<=2e6 verified against our previous package (erdos/1061/results/cnt_2000000.txt): 0 mismatches.
- Independent Python script `code/verify.py` (trial-division sigma, direct O(n) pair counting):
  - brute force S(200)=198; sampled per-n counts n=3,8,9,10,31,32 match (2,2,2,2,0,4);
  - prefix check 0 mismatches; cumulative S(2000000)=20617696.
- Output: `logs/verify.log`.

## Limitations

- Ordered pairs only; unordered = S/2 (no a=b solutions).
- Computation up to 5e6 only; asymptotic regime not reached.
- Per-n table verified in prefix and samples, not every entry independently by brute force.

## Novelty

Exact cumulative S(x) values at x=3e6, 4e6, 5e6 (and full per-n table to 5e6); OEIS only has per-n counts to 16384 and our own earlier package goes to 2e6.
