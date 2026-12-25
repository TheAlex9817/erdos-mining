# Erdős Problem #933 / OEIS A401022 — extension to n = 200,000,000 (933c)

## Claim

Partial computational result: exact values of A401022(n) for n = 1..200,000,000,
extending the documented OEIS b-file (n=1..10,000) and our prior packages
`erdos/933` (to 10^7) and `erdos/933b` (to 10^8). Global maximum over
n ≤ 2·10^8 is 10,871,635,968 at n = 134,217,728 (one new record beyond 10^8).
This does not prove or disprove the Erdos #933 limsup statement.

## Definition

A401022(n) = largest 3-smooth divisor of n(n+1) =
2^{v_2(n(n+1))} * 3^{v_3(n(n+1))}.

## Documented frontier (checked 2026-12-25)

- OEIS A401022: https://oeis.org/A401022 (b-file n=1..10000)
- Erdős Problem #933: https://www.erdosproblems.com/933
- Prior packages: `erdos/933` (1e7), `erdos/933b` (1e8).

## Method

`code/compute_a.c` (gcc -O3 -march=native -pthread): for each n compute
m = n(n+1) in 64 bits (n ≤ 2e8 gives m ≤ 4.0e16 < 2^64), remove factors of 2
and 3 by direct valuation, return 2^v2 * 3^v3. Range split across 2 threads;
segments concatenated in order. Run:
`nice -n 10 ./code/compute_a 200000000 a_tmp.u64 2`
Elapsed 6.44 s, max RSS 2696 KB (`logs/compute_stderr.log`).
Table gzip (`gzip -6`): `results/a_n_1_to_200000000.u64.gz` (52,267,115 bytes,
1,600,000,000 uncompressed bytes = 200,000,000 uint64 little-endian entries).

## Results

- Exact table n=1..200,000,000: `results/a_n_1_to_200000000.u64.gz`.
- Records: `results/records_2e8.csv` (27 records; 1 new beyond 1e8:
  n = 134,217,728, a(n) = 10,871,635,968 = 2^27 * 3^4).
- Global maximum: 10,871,635,968 at n = 134,217,728.

## Independent verification

`independent/verify.py` (`logs/verify.log`, VERIFICATION OK):
- streamed 200,000,000 entries; prefix 1..10,000 matches OEIS b-file
  (0 mismatches);
- full prefix 1..100,000,000 matches `erdos/933b` table exactly (0 mismatches,
  `results/reference_933b_1e8.u64.gz`);
- all 27 record values recomputed by direct independent v2/v3 valuation
  (0 mismatches);
- 3,000 sampled positions (stratified + random seed 20261225) recomputed
  directly (0 mismatches);
- global max and last record 134,217,728.

## Limitations

- Computational table only; no proof of the Erdos #933 statement.
- Only 3-smooth part stored; range limited to n ≤ 2e8.

## Novelty

Extends the exact tabulation of A401022 from our 1e8 frontier (933b) to
2e8, adding the new record a(134,217,728) = 10,871,635,968 (nearly 4x the
previous maximum 2,754,990,144).
