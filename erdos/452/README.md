# Erdős problem #452 / OEIS A400378 — computational extension

## Claim
Partial computational extension: exact values of A400378(n) for n = 102..5000, extending the OEIS b-file (n = 2..101). Maximum run length in [n,2n] of consecutive integers k with omega(k) > ln(ln(k)).

## Definition
- omega(k): number of distinct prime divisors of k.
- Condition: omega(k) > ln(ln(k)) (natural logarithm).
- a(n) = maximum number of consecutive integers in [n, 2n] all satisfying the condition.

Threshold convention: strict inequality `>`. For k with ln(k) <= 1 (only k=2 in range), ln(ln(k)) is negative and the condition is well-defined. The nearest approach to equality in [2, 10000] is at k=1618: omega=2 vs 1.9999851128 (difference 1.4887e-05), so no boundary ambiguity affects any reported value.

## Frontier
- OEIS A400378: https://oeis.org/A400378
- b-file: https://oeis.org/A400378/b400378.txt (n=2..101, a(101)=9)
- Erdős problem: https://www.erdosproblems.com/452
- No related/duplicate table extending beyond n=101 found in OEIS/erdosproblems as of 2026-12-25.

## Method
1. Sieve omega(k) (distinct prime factors) up to 2N (N=5000) using a linear sieve.
2. For each n, scan [n,2n], tracking consecutive runs satisfying the condition; record maximum.
3. Record first maximal witness interval for each n in results/witnesses.json.

## Results
- Prefix n=2..101 checked against OEIS b-file: 0 mismatches.
- New range n=102..5000: 4899 values.
- Minimum a(n) in new range: 5. Maximum: 29 (n=680..1332; peak run [1332,1360]).
- Values distribution in results/a_values_102_5000.csv and results/witnesses.json.
- Full table: results/a_values_102_5000.csv (n,a_n).

## Independent verification
- Recomputed omega by segmented sieve (primes up to sqrt(2N), segment size 1000) and by per-integer factorization: 0 mismatches vs linear sieve over [2,10000].
- All n=2..5000 recomputed with segmented omega: 0 mismatches in a(n).
- Checkpoints n=102,200,500,1000,2500,5000: linear == segmented.
- Witness runs and boundary values factorized individually (independent/verify.py, results/independent_witness_check.json): all omega values match.
- Boundary ambiguity: min difference 1.4887e-05 at k=1618.

## Limitations
- Computation limited to n <= 5000 (2N <= 10000). No asymptotic proof.
- Only first maximal witness per n recorded.
- Threshold uses real-valued natural log; strict >.

## Novelty
First published exact extension of A400378 beyond n=101 to n=5000 with independently verified sieve and witness runs, to our knowledge.

## Reproducibility
- Code in code/ and independent/.
- Run: `nice -n 10 python3 code/compute.py` (uses `SCRATCH_DIR` if set, otherwise a temporary directory).
- Logs: logs/run.log, logs/independent_run.log.