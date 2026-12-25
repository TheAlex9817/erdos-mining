# Erdős problem #1004 / OEIS A079008 extension

## Claim

Partial computational extension: exact values of A079008(n) for n = 51..100
(and further values up to n = 321 within the same sieve bound), with 0
mismatches against the OEIS prefix n = 1..50.

## Definition

A079008(n) = smallest k such that the n successive Euler totient values
phi(k), phi(k+1), ..., phi(k+n-1) are all distinct.

## Documented frontier

- OEIS A079008: https://oeis.org/A079008
- b-file (n = 1..50): https://oeis.org/A079008/b079008.txt
  - a(50) = 4097 (checked 2026-12-25).
- Related: A079007 (prime gaps distinctness), A079009 (2^n successive phi distinct).
- No larger published table found beyond the 50-term b-file.

## Method

1. Exact Euler phi sieve up to N = 10,000,000.
2. Sliding-window distinctness scan using a hash map of values, producing
   run length (number of consecutive distinct phi values) starting at each k.
3. For each n, a(n) = smallest k with run length >= n (linear scan from k=1).
4. Run time: sieve ~11.6s, scan ~24.2s; max run length within bound = 321.
   a(321) = 9,491,695 < 10,000,000.

## Exact new values (n = 51..100)

| n | a(n) |
|---|------|
| 51 | 4097 |
| 52 | 4097 |
| 53 | 6929 |
| 54 | 6929 |
| 55 | 6929 |
| 56 | 8827 |
| 57 | 8827 |
| 58 | 11479 |
| 59 | 11479 |
| 60 | 14130 |
| 61 | 14130 |
| 62 | 14130 |
| 63 | 14130 |
| 64 | 14130 |
| 65 | 14130 |
| 66 | 14130 |
| 67 | 14131 |
| 68 | 14427 |
| 69 | 14427 |
| 70 | 14437 |
| 71 | 14437 |
| 72 | 18755 |
| 73 | 25797 |
| 74 | 25797 |
| 75 | 32963 |
| 76 | 32963 |
| 77 | 32963 |
| 78 | 32963 |
| 79 | 32963 |
| 80 | 32963 |
| 81 | 32963 |
| 82 | 32963 |
| 83 | 32963 |
| 84 | 32963 |
| 85 | 32963 |
| 86 | 32963 |
| 87 | 32963 |
| 88 | 50896 |
| 89 | 50896 |
| 90 | 50896 |
| 91 | 50896 |
| 92 | 50896 |
| 93 | 60089 |
| 94 | 60089 |
| 95 | 64175 |
| 96 | 64175 |
| 97 | 64175 |
| 98 | 64175 |
| 99 | 64175 |
| 100 | 64175 |

## Independent verification

- Prefix n = 1..50 compared to OEIS b-file: 0 mismatches.
- Values n = 51..100 verified by direct Euler totient computation for each
  window: all distinct; minimality checked (window starting k-1 is not all
  distinct); monotonicity verified (no violations).
- Monotonicity: a(n) is non-decreasing in n (verified for n = 1..321).

## Limitations

- Results are exact only within the sieve bound N = 10,000,000.
- a(322) and beyond are not resolved by this run (would require larger sieve).
- No proof of minimality beyond exhaustive scan up to the bound.

## Novelty statement

This extends the OEIS A079008 table from 50 to 100 (and provides values up
to n = 321) using an exact phi sieve and sliding-window scan, with independent
direct-phi verification. Claim level: partial (computational extension).

## Files

- code/compute_a079008.py — sieve + sliding scan
- results/a079008_values.tsv — full table n = 1..321
- results/a079008_new_51_100.tsv — new values n = 51..100
- independent_verification/verify.py — verification script
- logs/compute.log — run log
