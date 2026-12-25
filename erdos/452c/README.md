# Erdős problem #452 / OEIS A400378 — extension to n = 5,000,000 (452c)

## Claim

Partial computational extension: exact values of A400378(n) for
n = 1,000,001..5,000,000 (4,000,000 new values), extending our prior package
`erdos/452b` (n = 1..1,000,000) and OEIS b-file (n = 2..101).

- New-range minimum a(n) = 17; new-range maximum a(n) = 25.
- a(n) = 25 for every n in [3,659,912, 5,000,000] (1,340,089 values); first
  attained at n = 3,659,912 with witness run [7,319,800, 7,319,824].
- Global maximum over 2 <= n <= 5,000,000 remains 29, at the same 653 indices
  n in [680, 1332] as before (witness run [1332, 1360]).

## Definition

- omega(k): number of distinct prime divisors of k.
- Condition: omega(k) > ln(ln(k)) (natural logarithm, strict).
- a(n) = maximum number of consecutive integers in [n, 2n] all satisfying it.

## Frontier

- OEIS A400378: https://oeis.org/A400378 (b-file n=2..101, a(101)=9)
- Prior packages: `erdos/452` (n=102..5000), `erdos/452b` (n=5001..1e6).
- No published table beyond n=101 found (checked 2026-12-25).

## Method

Same algorithm as `erdos/452b/code/compute.py`:
linear sieve for omega up to 2N (N=5,000,000); good[k] = omega(k) > ln ln k;
maximal runs; heap of runs with R <= 2n, L >= n; compute a(n) for n=2..5e6.
Single Python process, nice 10. Compute runtime 54.79 s (`logs/compute_run.log`).
Witness check: `code/witnesses.py` (`logs/witnesses_run.log`).

## Results

- `results/a_values_1000001_5000000.csv` — 4,000,000 new values (42 MB).
- `results/summary.json`, `results/new_max_indices.json`,
  `results/global_max_indices_ranges.json`, `results/witnesses_sample.json`.
- References: `results/reference_452_102_5000.csv`,
  `results/reference_452b_5001_1000000.csv`, `results/oeis_b400378_2_101.txt`.

## Independent verification

`independent/verify.py` (`logs/verify.log`, DONE; runtime 69.32 s, 719 MB):
- independent omega computation (prime sieve + multiples) up to 10,000,000;
- OEIS prefix n=2..101: 0 mismatches;
- n=102..5000 vs `erdos/452`: 0 mismatches;
- n=5001..1,000,000 vs `erdos/452b`: 0 mismatches;
- n=1,000,001..5,000,000 vs new CSV: 0 mismatches;
- min boundary distance |omega - ln ln k| = 1.4887e-05 at k=1618 (no
  borderline ambiguity);
- factorization checks for witness runs [1332,1360], [1039430,1039452],
  [7319800,7319824]: OK;
- global max 29, count 653, range 680..1332.

## Limitations

- Computation up to 5,000,000 only.
- Boundary uses floating log; minimum gap 1.49e-5 and direct omega integer
  factorization checks support correctness but no formal proof.
- No new global maximum beyond 29; extension is exact table data.

## Novelty

Extends exact A400378 values to n = 5,000,000 (4M new values beyond 452b),
including the new-range maximum 25 on [3,659,912, 5,000,000] and witness run
[7,319,800, 7,319,824].
