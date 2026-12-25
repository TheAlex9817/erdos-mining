# Erdős problem #452 / OEIS A400378 — deeper computational extension

## Claim
Partial computational extension: exact values of A400378(n) for n = 5001..1000000, extending the prior package (n = 102..5000) and the OEIS b-file (n = 2..101). Maximum run length in [n,2n] of consecutive integers k with omega(k) > ln(ln(k)).

## Definition
- omega(k): number of distinct prime divisors of k.
- Condition: omega(k) > ln(ln(k)) (natural logarithm), strict.
- a(n) = maximum number of consecutive integers in [n, 2n] all satisfying the condition.

## Frontier
- OEIS A400378: https://oeis.org/A400378 (b-file n = 2..101, a(101)=9).
- No published table extending beyond n=101 found (checked 2026-12-25).
- Prior package: erdos/452 (n = 102..5000).

## Method
1. Linear sieve for omega(k) up to 2N (N=1000000).
2. For each n, determine maximal runs of consecutive good integers and compute a(n) via boundary/internal run analysis.
3. Independent verification with segmented sieve and direct factorization.

## Results
- New range n=5001..1000000: 995000 values.
- Minimum a(n) in new range: 7. Maximum a(n) in new range: 23.
- a(n)=23 for n = 519726..1000000 (witness run [1039430,1039452]).
- Global maximum over n=2..1000000 remains 29 (n=680..1332; witness [1332,1360]).
- Prefix n=2..101 and n=102..5000: 0 mismatches.

## Independent verification
- Segmented sieve (all primes up to sqrt(2N)): 0 mismatches vs linear sieve over full range.
- a(n) recomputed independently: 0 mismatches in all ranges.
- Factorization of witness runs [1332,1360] and [1039430,1039452]: all omega values match.
- Boundary ambiguity: min difference 1.4887169558219782e-05 at k=1618.

## Limitations
- Computation limited to n <= 1000000. No asymptotic proof.
- Only first maximal witness per sampled n recorded.
- Threshold uses real-valued natural log; strict >.

## Reproducibility
- Code in code/, independent/verify.py.
- Run: `nice -n 10 python3 code/compute.py` (uses SCRATCH_DIR if set).
- Logs: logs/run.log, logs/independent_run.log.
