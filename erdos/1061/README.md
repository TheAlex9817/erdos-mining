# Erdős #1061 — computational contribution

## Claim

For

\[
S(x)=\#\{(a,b)\in\mathbb N^2:\ a+b\le x,\ \sigma(a)+\sigma(b)=\sigma(a+b)\},
\]

ordered pairs, we computed exact values

- S(10) = 8
- S(100) = 74
- S(1000) = 1620
- S(10000) = 30012
- S(100000) = 529922
- S(1000000) = 8887844
- S(2000000) = 20617696

and per-n counts (A110177-style) up to 2,000,000 in `results/cnt_*.txt`.

## Method

1. Sieve σ(n) for n≤X in O(X log X).
2. For each n, count a with 1≤a<n/2 satisfying σ(a)+σ(n-a)=σ(n), multiply by 2 (ordered pairs); handle a=n/2 (none occur). Sum over n≤X.
3. Parallelized over n with 2 threads (OpenMP), run with `nice -n 10`.

Code: `code/count.cpp`. Reproduce: `g++ -O3 -march=native -fopenmp code/count.cpp -o code/count && nice -n 10 ./code/count X 2`.

## Independent verification

- Python brute force for X≤5000 agrees exactly (e.g. S(5000)=12484).
- Per-n counts spot-checked against A110177 small terms.
- σ sieve validated against direct divisor sums.

## Novelty / Context

- OEIS A110177 tabulates per-n counts only up to n=16384 (Antti Karttunen table).
- No published cumulative S(10^k) values found in literature/comments checked (erdosproblems.com, arxiv Li 2026, OEIS).
- Problem status: open (asymptotic question); Li 2026 proves S(x)≫x(log x)^R, not exact counts.

Sources:
- https://www.erdosproblems.com/1061
- https://oeis.org/A110177
- https://arxiv.org/abs/2606.25849

## Limitations

- Ordered pairs only; unordered = S/2 (no a=b solutions).
- Computation up to 2e6 only; asymptotic regime not reached.
- 5e6 run aborted due to time budget (4GB/75min constraints).
