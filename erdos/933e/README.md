# Erdős Problem #933 / OEIS A401022 — extension to n = 400,000,000 (933e)

## Claim

Partial computational result: exact values of A401022(n) for
n = 300,000,001..400,000,000 (100,000,000 new values), extending the OEIS
b-file (n = 1..10,000) and our prior packages `erdos/933` (10^7),
`erdos/933b` (10^8), `erdos/933c` (2·10^8) and `erdos/933d` (3·10^8).
The prefix n <= 300,000,000 is the exact table in `erdos/933d`
(`results/a_n_1_to_300000000.u64.gz`), already submitted.

No new global record appears in (3·10^8, 4·10^8]: the range maximum is
4,586,471,424 at n = 304,087,040, below the prior global maximum
10,871,635,968 at n = 134,217,728 (27 records total, unchanged from 933d).
This does not prove or disprove the Erdős #933 limsup statement.

## Definition

A401022(n) = largest 3-smooth divisor of n(n+1) =
2^{v_2(n(n+1))} · 3^{v_3(n(n+1))}.

## Documented frontier (checked 2026-12-25)

- OEIS A401022: https://oeis.org/A401022 (b-file n = 1..10000)
- Erdős Problem #933: https://www.erdosproblems.com/933
- Prior packages: `erdos/933` (10^7), `933b` (10^8), `933c` (2e8),
  `933d` (3e8).

## Method

`code/compute_a.c` (gcc -O3 -march=native -pthread): for each n compute
m = n(n+1) in 64 bits (n <= 4e8 gives m <= 1.6e17 < 2^64), remove factors of
2 and 3 by direct valuation, return 2^v2 · 3^v3. Range split across 2
threads; segments concatenated in order.
Run:
`nice -n 10 ./code/compute_a 400000000 scratch/a_tmp.u64 2`
then `tail -c 800000000 scratch/a_tmp.u64 | gzip -6 >
results/a_n_300000001_400000000.u64.gz`.
Elapsed 14.83 s, max RSS 2,764 KB (`logs/compute_stderr.log`).
Table `results/a_n_300000001_400000000.u64.gz` is 100,000,000 uint64
little-endian entries (800,000,000 bytes uncompressed).

## Results

- New range: `results/a_n_300000001_400000000.u64.gz` (100M entries).
- First value a(300,000,001) = 2; last value a(400,000,000) = 1024.
- Range maximum 4,586,471,424 at n = 304,087,040.
- Global maximum over n <= 4·10^8 remains 10,871,635,968 at n = 134,217,728
  (`results/reference_933d_records.csv`); no new global records.
- Summary: `results/summary.json`.

## Independent verification

`verify.py` (`logs/verify.log`, VERIFICATION OK, 83.09 s, 40 MB):
- streamed all 100,000,000 entries of the new range;
- computed a_direct(n) = 2^{v2(n(n+1))} 3^{v3(n(n+1))} independently in Python
  for every n in 300,000,001..400,000,000: **0 mismatches**;
- checked count, first and last values, and range maximum;
- checked prior global maximum from `results/reference_933d_records.csv`
  (10,871,635,968 at 134,217,728) exceeds the new range maximum, so no new
  global record.

## Limitations

- Computational table only; no proof of the Erdős #933 limsup statement.
- Only the 3-smooth part is stored; claim covers n <= 4·10^8.
- Prefix n <= 3·10^8 is not repeated here; it is the already submitted
  933d table. The new range is verified exhaustively.

## Novelty

Extends the exact tabulation of A401022 from 3·10^8 (933d) by 10^8 new values
to 4·10^8, with zero new global records.
