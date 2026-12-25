# Erdős problem #452 / OEIS A400378 — extension to n = 10,000,000 (452d)

## Claim

Partial computational extension: exact values of A400378(n) for
n = 5,000,001..10,000,000 (5,000,000 new values), extending our prior
packages `erdos/452` (n = 102..5000), `erdos/452b` (n = 5001..1,000,000),
`erdos/452c` (n = 1,000,001..5,000,000) and the OEIS b-file (n = 2..101).

- Distribution in the new range:
  - a(n) = 25 for n in [5,000,001, 7,463,544] (2,463,544 values);
  - a(7,463,545) = 27 (single index);
  - a(n) = 29 for n in [7,463,546, 10,000,000] (2,536,455 values).
- Global maximum over 2 <= n <= 10,000,000 remains 29, at 2,537,108 indices:
  the prior block [680, 1332] (653 indices) plus the new block
  [7,463,546, 10,000,000] (2,536,455 indices).
- New-range minimum is 25; new-range maximum is 29. No new record value
  beyond 29 appears (record events still end at n = 680).
- Length-29 witness run: [14,927,064, 14,927,092]; length-25 witness run:
  [7,319,800, 7,319,824].

## Definition

- omega(k): number of distinct prime divisors of k.
- Condition: omega(k) > ln(ln(k)) (natural logarithm, strict).
- a(n) = maximum number of consecutive integers in [n, 2n] all satisfying it.

## Frontier

- OEIS A400378: https://oeis.org/A400378 (b-file n=2..101, a(101)=9)
- Prior packages: `erdos/452` (n=102..5000), `erdos/452b` (n=5001..1e6),
  `erdos/452c` (n=1000001..5000000).
- Problem: https://www.erdosproblems.com/452
- No published table beyond n=101 found (checked 2026-12-25).

## Method

Same algorithm as `erdos/452c/code/compute.py`:
linear sieve for omega up to 2N (N=10,000,000); good[k] = omega(k) > ln ln k;
maximal runs; heap of runs with R <= 2n, L >= n; compute a(n) for n=2..1e7.
Single Python process, 2 threads, nice 10.
Compute runtime 97.31 s (elapsed 99.94 s, max RSS 1,969,628 KB);
witness check: `code/witnesses.py` (54.77 s, max RSS 299,424 KB).

## Results

- `results/a_values_5000001_10000000.csv` — 5,000,000 new values (53 MB).
- `results/summary.json`, `results/new_max_indices.json`,
  `results/global_max_indices_ranges.json`, `results/witnesses_sample.json`.
- References: `results/reference_452_102_5000.csv`,
  `results/reference_452b_5001_1000000.csv.gz`,
  `results/reference_452c_1000001_5000000.csv.gz`,
  `results/oeis_b400378_2_101.txt`.

## Independent verification

`independent/verify.py` (`logs/verify.log`, DONE; runtime 93.93 s, 1.47 GB):
- independent omega computation (prime sieve + multiples) up to 20,000,000;
- OEIS prefix n=2..101: 0 mismatches (100 terms);
- n=102..5000 vs `erdos/452`: 0 mismatches;
- n=5001..1,000,000 vs `erdos/452b`: 0 mismatches;
- n=1,000,001..5,000,000 vs `erdos/452c`: 0 mismatches;
- n=5,000,001..10,000,000 vs new CSV: 0 mismatches;
- min boundary distance |omega - ln ln k| = 1.4887e-05 at k=1618 (no
  borderline ambiguity);
- factorization checks for witness runs [1332,1360], [1039430,1039452],
  [7319800,7319824], [14927064,14927092]: OK;
- global max 29, count 2,537,108, range 680..10,000,000.

## Limitations

- Computation up to 10,000,000 only.
- Boundary uses floating log; minimum gap 1.49e-5 and direct omega integer
  factorization checks support correctness but no formal proof.
- No new global maximum beyond 29; extension is exact table data.

## Novelty

Extends exact A400378 values to n = 10,000,000 (5M new values beyond 452c),
including the new plateau a(n)=29 on [7,463,546, 10,000,000] and the
length-29 witness run [14,927,064, 14,927,092].
