# Erdős #685 — omega of binomial coefficients

## Claim
We provide an exact census of `ω(C(n,k))` (number of distinct prime divisors of the binomial coefficient) for all `1 ≤ k ≤ n` up to `n ≤ 10000`, together with per-`n` maxima, record-breaking pairs, distribution, and comparison to the conjectured asymptotic `k · Σ_{k<p<n} 1/p` at selected `(n,k)`. This extends the published OEIS frontiers (A048571 triangle to `n=100`, A048273 maxima to `n=1000`) to `n=10000`.

## Definition
`ω(m)` = number of distinct prime divisors of `m`. For `m=1`, `ω=0`. `C(n,k)=n!/(k!(n-k)!)`.

## Method
- Sieve primes up to `N`.
- For each `n`, for each prime `p ≤ n`, `p ∤ C(n,k)` iff every base-`p` digit of `k` is ≤ the corresponding digit of `n` (Lucas theorem). Enumerate those `k` and decrement a counter initialized to `π(n)`.
- Independent verification: Legendre's formula `v_p(C(n,k)) = v_p(n!) - v_p(k!) - v_p((n-k)!)`; `ω` = count of primes with `v>0`. Full agreement on `n ≤ 60` and on sampled pairs up to `10000`.

## Results
See `results/summary.txt`, `results/records.csv`, `results/per_n_max.csv`, `results/histogram.csv`, `results/selected.csv`, `results/full_table_omega.csv` (n≤1000, includes k=0 and n=0 rows for OEIS triangle alignment; nontrivial pairs 1≤k≤n = 50,005,000).

## Reproduction
```
g++ -O2 -std=c++17 code/compute.cpp -o compute
./compute 10000 1000 results
g++ -O2 -std=c++17 code/verify_legendre.cpp -o verify
./verify range 60 results/verify_range.csv
```

## Novelty / Context
- OEIS A048571 (T(n,k)=ω(C(n,k))): triangle published to n=100 (T. D. Noe b-file).
- OEIS A048273 (max over k): published to n=1000 (T. D. Noe).
- Our census extends both to n=10000 with exact per-pair values (full table to 1000).
- Erdős #685 asks asymptotic; our data provide exact finite comparison.

Sources:
- https://www.erdosproblems.com/685
- https://oeis.org/A048571
- https://oeis.org/A048273
- Goetgheluck, "On prime divisors of binomial coefficients", Math. Comp. 51 (1988).

## Limitations
- Full pair table stored only to n=1000; aggregates to 10000.
- Asymptotic comparison is numerical, not proof.
