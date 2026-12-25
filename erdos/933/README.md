# Erdős Problem #933 / OEIS A401022 — computational extension

## Claim

Partial computational result: exact values of A401022(n) for n = 1..10,000,000, extending the documented OEIS b-file range n = 1..10,000. This does not prove or disprove the Erdős #933 limsup statement.

## Definition

A401022(n) = largest 3-smooth divisor of n(n+1).

Equivalently

a(n) = 2^{v_2(n(n+1))} * 3^{v_3(n(n+1))} = A065331(n) * A065331(n+1).

A value is 3-smooth iff its only prime factors are 2 and 3.

## Documented frontier (checked 2026-12-25)

- OEIS A401022: "Largest 3-smooth divisor of n*(n+1)." https://oeis.org/A401022
- OEIS b-file: Seiichi Manyama, "Table of n, a(n) for n = 1..10000": https://oeis.org/A401022/b401022.txt
- Erdős Problem #933: https://www.erdosproblems.com/933
- Fresh check found no published table beyond n = 10000 in the above sources.

Documented last values: a(9998)=18, a(9999)=144, a(10000)=16.

## Method

For each n, compute m = n(n+1) (fits in 64 bits for n <= 10^7), then remove all factors of 2 and 3 by direct valuation; the remaining cofactor is discarded. The retained 2^a 3^b is a(n).

Implementation: code/compute_a.c, compiled with gcc -O3 -march=native -pthread. Range split across at most 2 threads; each thread writes a binary segment, then segments are concatenated in n order. All arithmetic uses uint64_t; maximum value 136,048,896 is far below 2^64, so no overflow occurs.

## Exact results

- New exact range: n = 1..10,000,000.
- Global maximum: 136,048,896 at n = 9,034,496.
- Records (new maxima) count: 22; full list in results/records.csv.
- Checkpoints (running maximum):
  - n <= 1,000,000: 17,915,904 at n = 483,327
  - n <= 2,000,000: 17,915,904 at n = 483,327
  - n <= 3,000,000: 18,874,368 at n = 2,097,152
  - n <= 4,000,000: 40,310,784 at n = 3,995,648
  - n <= 5,000,000: 40,310,784 at n = 3,995,648
  - n <= 6,000,000: 40,310,784 at n = 3,995,648
  - n <= 7,000,000: 42,467,328 at n = 6,815,744
  - n <= 8,000,000: 51,018,336 at n = 7,971,615
  - n <= 9,000,000: 51,018,336 at n = 7,971,615
  - n <= 10,000,000: 136,048,896 at n = 9,034,496

Table file: results/a_n_1_to_10000000.u64.gz (little-endian uint64, n = 1..10,000,000).

## Independent verification

- independent/verify.py:
  - full prefix n = 1..10,000 compared with OEIS b-file: 0 mismatches.
  - all 22 record values recomputed by independent direct v2/v3 valuation of n(n+1): 0 mismatches.
  - 2,099 sampled positions (stratified, random seed 20261225, plus neighbors of records) recomputed independently: 0 mismatches.
  - overflow check: all values < 2^64.
  - record maximum scan is exhaustive over all 10,000,000 entries, not sampled.
- Observed output saved in logs/verify.log.

## Limitations

- This is a computational extension of a table, not a proof of the Erdős #933 limsup claim.
- Range limited to n <= 10^7 due to chosen budget; no claim about larger n.
- Only the 3-smooth part is retained; full factorization of n(n+1) is not stored.

## Novelty statement

Extends the exact, reproducible tabulation of OEIS A401022 from n = 1..10,000 to n = 1..10,000,000, with independently verified prefix match and record list. No published later table was found in the checked sources as of 2026-12-25.
