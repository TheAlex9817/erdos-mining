# Erdős Problem #683 — Computational census up to N=10000

## Claim

For `1 <= n <= 10000`, for every `1 <= k <= floor(n/2)`, we computed `P(n,k)`, the largest prime factor of `C(n,k)`, using exact integer/Legendre valuations. The data supports the published Sylvester-Schur bound `P(n,k) > k` with zero exceptions in range.

This is a finite computational census, not a proof of the asymptotic conjecture. In this range, the data gives the upper bound `c <= 0.46497352071792686` on any admissible constant (binding witness `(n,k,P) = (10,3,5)`) and verifies the inequality for every `0 < c <= 0.46497352071792686`.

## Exact definition

`P(n,k) = largest prime factor of binomial(n,k)`. Inequality (problem statement): there exists `c>0` such that `P(n,k) >= min(n-k+1, k^(1+c))` for `0 < k <= n/2`.

## Documented frontier

- Problem page: https://www.erdosproblems.com/683
- Problem of the day: https://erdosproblemaday.com/problem/683
- UnsolvedMath mirror: https://www.unsolvedmath.com/problems/EP-683
- Formal statement: FormalConjectures `ErdosProblems/683.lean` (theorem `erdos_683`, category research open).
- Sylvester-Schur: `P(n,k) > k` for `k <= n/2` (proved).
- Erdős [Er55d]: `P(n,k) >> min(n-k+1, k log k)`.
- Heuristic: `P(n,k) > exp(c sqrt(k))`.
- Related: Erdős problem #961 (essentially equivalent).
- OEIS: A006530 (largest prime factor), A074399 (largest prime factor of n(n+1)), A121359 (largest prime factor of tetrahedral numbers).
- Literature: Erdős, C. B. Lacampagne, J. L. Selfridge (1988) prime factors of binomial coefficients; Erdős 1978-46 (Rényi).
- Prior package: `erdos/683` (N=5000 census; this package extends it).

Fresh check on 2026-12-25 found no published computational frontier beyond N=5000 and no full `P(n,k)` table for larger N in accessible sources.

## Method

- Sieve smallest prime factor (SPF) up to N=10000.
- For each n, iterate k=1..floor(n/2), maintaining prime exponent vector of C(n,k) via recurrence `C(n,k)=C(n,k-1)*(n-k+1)/k`, factoring terms with SPF.
- `P` = largest prime with positive net exponent. Written to `results/p_table.csv.gz`.
- Independent verification: Legendre valuations `v_p(n!)-v_p(k!)-v_p((n-k)!)` on 2000 random pairs plus 50 extremal (smallest-c) pairs plus positive controls; 0 mismatches.
- Prefix N<=5000 verified against `erdos/683` with 0 mismatches.

## Exact results (N=10000)

- Total pairs (n,k): 25,000,000.
- Sylvester-Schur exceptions (P <= k): 0.
- Binding upper bound on c from pairs with `P < n-k+1`, `k >= 2`: `c <= 0.46497352071792686` at `(n,k,P) = (10,3,5)`.
- The finite census verifies the inequality in range for every `0 < c <= 0.46497352071792686`.
- Top small-c pairs unchanged from N=5000 range (binding witness (10,3,5), then (9,2,3), (28,5,13), (126,13,61), etc.; see `results/census_summary.json`).

## Independent verification

- `code/verify.py`: positive controls (8 known values) all OK.
- Prefix N<=5000 vs `erdos/683` table: 0 mismatches.
- 2000 random pairs vs table: 0 mismatches.
- 50 smallest-c extremal pairs vs Legendre: 0 mismatches.
- Sylvester violations in sample: 0.
- Binding c upper bound reproduced: 0.46497352071792686.

## Novelty

No published full table of `P(n,k)` for N up to 10000 found in accessible sources (OEIS A006530 is single-argument; A074399/A121359 are different polynomials). This is a finite census, not a new theorem; c estimate is a finite-data upper bound on admissible c, not a proof.

## Limitations

- Finite range only; asymptotic conjecture unproven.
- `c <= 0.46497352071792686` is a finite-range upper bound from the binding witness, not a lower bound or proof of existence; larger N may lower it.
- Table stored compressed; full reproduction requires rerunning compute script.
- Compute used ~3.0 min wall time, single process, 2 threads cap, under 4 GB RAM.

## Files

- code/compute_census.py
- code/verify.py
- results/p_table.csv.gz
- results/census_summary.json
- logs/compute.log, logs/verify.log
- manifest.sha256
