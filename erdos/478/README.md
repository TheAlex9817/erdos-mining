# Erdos Problem #478 / OEIS A210184 — factorial residues mod p (verified census)

## Claim

Partial computational result: exact values of |A_p| = |{k! mod p : 1 <= k <= p-1}| for every prime p <= 2,000,000, extending the largest independently verified census (David Balsa, p <= 300,000, VERIFIED) and the OEIS A210184 b-file (first 10,000 primes, p ~ 104,729). This is a finite computation; it does not prove the asymptotic (1 - 1/e) p.

## Definition

For a prime p, A_p = { k! mod p : 1 <= k < p } (nonzero residues). We report |A_p|. Note: OEIS A210184 counts one more, because it also includes the residue 0 contributed by p! (and larger factorials); hence |A_p| = A210184(p) - 1.

## Documented frontier (verified 2026-12-26)

- OEIS A210184: https://oeis.org/A210184 — Amiram Eldar table n=1..10000 (p up to 104729), includes residue 0.
- Erdos problem #478: https://www.erdosproblems.com/478 (open).
- erdosproblemaday #478: https://erdosproblemaday.com/problem/478 (open; SKIPPED).
- Verified submission (David Balsa): p <= 300,000 (VERIFIED).
- Partial submission (backlands420): p <= 10,000,000 (PARTIAL, sample-checked).
- No known published verified census beyond p = 300,000 at time of this work.

## Method

- Exact sieve of Eratosthenes up to N = 2,000,000.
- For each prime p: iterate k = 1..p-1, maintaining f = k! mod p, marking seen residues in a byte array; count distinct. Reset only touched entries (O(distinct) reset).
- Implemented in C (code/census478.c), compiled gcc -O2, run with nice -n 10, single-threaded.
- No probable-prime tests; primality exact via sieve.

## Results

See results/census_p_le_2e6.txt (one line per prime: p |A_p|). 148,933 primes; largest 1,999,993. Mean |A_p|/p = 0.632116 (1-1/e = 0.632121). Independent verification in independent_verification/verify.py.

## Independent verification

- independent_verification/verify.py:
  - completeness: all primes <= 2,000,000 present, sorted, unique (vs independent sieve).
  - all entries prime (Miller-Rabin) and counts in [1, p-1].
  - prefix p corresponding to first 10,000 primes matches OEIS A210184 b-file with 0 mismatches (after subtracting 1).
  - direct recomputation of |A_p| in pure Python for a sample of primes (first, every 1000th, last 20) with 0 mismatches.
- Negative control: flipping a count is detected.

## Limitations

- Finite computation, not a proof for all primes.
- Range p <= 2,000,000 only.
- Does not address socialist primes or the asymptotic.

## Novelty statement

This provides an independently verified exact census extending the verified frontier for |A_p| from p = 300,000 to p = 2,000,000, with full reproducibility and certificate. It is a computational extension, not a solution to Erdos problem #478.
