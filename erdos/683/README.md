# Erdős Problem #683 — Computational census up to N=5000

## Claim

For `1 <= n <= 5000`, for every `1 <= k <= floor(n/2)`, we computed `P(n,k)`, the largest prime factor of `C(n,k)`, using exact integer/Legendre valuations. The data supports the published Sylvester-Schur bound `P(n,k) > k` with zero exceptions in range.

This is a finite computational census, not a proof of the asymptotic conjecture. In this range, the data gives the upper bound c <= 0.46497352071792686 on any admissible constant (binding witness (10,3,5)) and verifies the inequality for every 0 < c <= 0.46497352071792686.

## Exact definition

`P(n,k) = largest prime factor of binomial(n,k)`. Inequality (problem statement): there exists `c>0` such that `P(n,k) >= min(n-k+1, k^(1+c))` for `0 < k <= n/2`.

## Documented frontier

- Problem page: https://www.erdosproblems.com/683
- Formal statement: FormalConjectures `ErdosProblems/683.lean` (theorem `erdos_683`, category research open).
- Sylvester-Schur: `P(n,k) > k` for `k <= n/2` (proved).
- Erdős [Er55d]: `P(n,k) >> min(n-k+1, k log k)`.
- Heuristic: `P(n,k) > exp(c sqrt(k))`.
- Related: Erdős problem #961 (essentially equivalent).
- OEIS: A006530 (largest prime factor), A074399 (largest prime factor of n(n+1)), A121359 (largest prime factor of tetrahedral numbers).
- Literature links via OEIS A074399/A121359: Thomas Bloom, Problem 683; Erdős problems database.

## Method

- Sieve smallest prime factor (SPF) up to N=5000.
- For each n, iterate k=1..floor(n/2), maintaining prime exponent vector of C(n,k) via recurrence C(n,k)=C(n,k-1)*(n-k+1)/k, factoring terms with SPF.
- P = largest prime with positive net exponent. Written to `results/p_table.csv.gz`.
- Independent verification: Legendre valuations v_p(n!)-v_p(k!)-v_p((n-k)!) for 2000 random pairs + 50 extremal pairs; 0 mismatches.

## Exact results (N=5000)

- Total pairs (n,k): 6,250,000.
- Sylvester-Schur exceptions (P <= k): 0.
- Binding upper bound on c from pairs with `P < n-k+1`, `k >= 2`: `c <= 0.46497352071792686` at `(n,k,P)=(10,3,5)`.
- The finite census verifies the inequality in range for every `0 < c <= 0.46497352071792686`.
- Top small-c pairs include (9,2,3), (28,5,13), (126,13,61), etc. (see results/census_summary.json).

## Independent verification

- `code/verify.py`: positive controls (8 known values) all OK.
- 2000 random pairs vs table: 0 mismatches.
- 50 smallest-c extremal pairs vs Legendre: 0 mismatches.
- Sylvester violations in sample: 0.

## Novelty

No published full table of P(n,k) for n up to 5000 found in accessible sources (OEIS A006530 is single-argument; A074399/A121359 are different polynomials). This is a finite census, not a new theorem; c estimate is a finite-data lower bound on c, not a proof.

## Limitations

- Finite range only; asymptotic conjecture unproven.
- `c <= 0.46497352071792686` is a finite-range upper bound from the binding witness, not a lower bound or proof of existence; larger N may lower it.
- Table stored compressed; full reproduction requires rerunning compute script.

## Files

- code/compute_census.py
- code/verify.py
- results/p_table.csv.gz
- results/census_summary.json
- logs/compute.log, logs/verify.log
- manifest.sha256