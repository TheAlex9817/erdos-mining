# Erdős Problem #933 / OEIS A401022 — extension to n = 300,000,000 (933d)

## Claim

Partial computational result: exact values of A401022(n) for n = 1..300,000,000,
extending the documented OEIS b-file (n=1..10,000) and our prior packages
`erdos/933` (to 10^7), `erdos/933b` (to 10^8) and `erdos/933c` (to 2*10^8).
No new record appears in (2*10^8, 3*10^8]: the global maximum over
n <= 3*10^8 remains 10,871,635,968 at n = 134,217,728 (27 records total).
This does not prove or disprove the Erdos #933 limsup statement.

## Definition

A401022(n) = largest 3-smooth divisor of n(n+1) =
2^{v_2(n(n+1))} * 3^{v_3(n(n+1))}.

## Documented frontier (checked 2026-12-25)

- OEIS A401022: https://oeis.org/A401022 (b-file n=1..10000)
- Erdos Problem #933: https://www.erdosproblems.com/933
- Prior packages: `erdos/933` (1e7), `erdos/933b` (1e8), `erdos/933c` (2e8).

## Method

`code/compute_a.c` (gcc -O3 -march=native -pthread): for each n compute
m = n(n+1) in 64 bits (n <= 3e8 gives m <= 9.0e16 < 2^64), remove factors of 2
and 3 by direct valuation, return 2^v2 * 3^v3. Range split across 2 threads;
segments concatenated in order. Run:
`nice -n 10 ./code/compute_a 300000000 a_tmp.u64 2`
Elapsed 9.36 s, max RSS 2,712 KB (`logs/compute_stderr.log`).
Table gzip (`gzip -6`): `results/a_n_1_to_300000000.u64.gz` (78,400,397 bytes,
2,400,000,000 uncompressed bytes = 300,000,000 uint64 little-endian entries).

## Results

- Exact table n=1..300,000,000: `results/a_n_1_to_300000000.u64.gz`.
- Records: `results/records_3e8.csv` (27 records; none new beyond 2e8).
- Global maximum: 10,871,635,968 at n = 134,217,728 = 2^27 * 3^4 (from 933c).
- Last value a(300,000,000) = 768.

## Independent verification

`independent/verify.py` (`logs/verify.log`, VERIFICATION OK):
- streamed 300,000,000 entries; prefix 1..10,000 matches OEIS b-file
  (0 mismatches);
- full prefix 1..200,000,000 matches `erdos/933c` table exactly (0 mismatches,
  `results/reference_933c_2e8.u64.gz`);
- all 27 record values recomputed by direct independent v2/v3 valuation
  (0 mismatches);
- 3,000 sampled positions (stratified + random seed 20261226) recomputed
  directly (0 mismatches);
- 0 new records in (2e8, 3e8]; global max and last record n=134,217,728.

## Limitations

- Computational table only; no proof of the Erdos #933 statement.
- Only 3-smooth part stored; range limited to n <= 3e8.
- No new record beyond 2e8; the extension adds exact table values only.

## Novelty

Extends the exact tabulation of A401022 from our 2e8 frontier (933c) to 3e8
(100,000,000 new exact values), confirming the global maximum 10,871,635,968
at n=134,217,728 with no new record in (2e8, 3e8].
