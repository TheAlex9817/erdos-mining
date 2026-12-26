# Erdős problem #244 / Romanoff p + 2^k census

## Claim

Partial computational result: exact census of integers `n <= 10^7` that are **not**
representable as `p + 2^k` with `p` prime and `k >= 0`.

- Nonrepresentable integers `<= 10^7`: **4,757,267** (of 10,000,000).
- Nonrepresentable odd integers `<= 10^7`: **421,863** (of 5,000,000 odd).
- Representable density at `10^7`: `5,242,733 / 10,000,000 = 0.5242733`.
- Odd representable density at `10^7`: `4,578,137 / 5,000,000 = 0.9156274`.

The full list is `results/nonrepresentable_p2_1e7.txt`; the odd subsequence is
`results/nonrepresentable_odd_p2_1e7.txt`.

## Definition

For base `C = 2`, `S_2 = { p + floor(2^k) : p prime, k >= 0 } = { p + 2^k }`.
This package counts the complement up to `X = 10^7`. For comparison, base `C = 3`
is also sieved: `p + 3^k` has 3,512,350 representable and 6,487,650
nonrepresentable integers up to `10^7`.

## Method

1. Sieve primes up to `N = 10,000,000` (664,579 primes).
2. For base 2, powers `2^k <= N` (24 powers). For every prime `p`, mark
   `p + 2^k` representable.
3. Emit every `n <= N` not marked.
4. Run under `nice -n 10`, single-threaded, peak memory below 4 GB.
5. Base 3 uses the same method with 15 powers `3^k`.

Code: `code/census244.c`. Logs: `logs/census_p2.log`, `logs/census_p3.log`.

## Independent verification

`verify.py` independently re-sieves primes, recomputes the base-2 and base-3
representation bitsets, checks both counts, streams the two list files line by
line against the recomputed complement, checks the first 10,000 odd terms against
the OEIS A006285 b-file, and checks `manifest.sha256`.

Result of `python3 verify.py`: PASS (all checks).

## Density table

See `results/density_table.tsv`.

## Sources checked (2026-12-26 UTC)

- https://www.erdosproblems.com/244
- https://erdosproblemaday.com/problem/244
- https://erdosproblemaday.com/report/244
- https://erdosproblemaday.com/submission/yfwhw6
- https://mathmining.xyz (RAW/NOORIG embedded)
- https://oeis.org/A006285/b006285.txt

MathMining check: problem 244 has a verified row
`yfwhw6|244|2026-12-24|David Balsa|PARTIAL|VERIFIED`; no `thealex9817` row
for problem 244; no `NOORIG` entry for `yfwhw6`. Snapshots and hashes are in
`logs/snapshots/` and `logs/sources_2026-12-26.txt`.

## Limitations

- Exact only for `n <= 10^7`; no asymptotic or density proof.
- Base 3 odd nonrepresentability is trivially almost all integers because an odd
  `n` requires `p = 2`.
- No claim of a new theorem or of settling Erdős problem 244.
EOF