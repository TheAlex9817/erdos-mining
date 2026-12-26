# Erdős #821 — exact census of g(n)=#{m:φ(m)=n} for n ≤ 10^7

## Claim

`g(n)` counts the number of positive integers `m` with Euler totient `φ(m)=n`.
This package gives the exact value of `g(n)` for every `1 ≤ n ≤ 10^7`
(20,000,002 bytes, `uint16` little-endian array of length 10,000,001 in
`results/g_1e7.bin`), together with the complete record table and argmax.

Result: `max_{1≤n≤10^7} g(n) = 6311`, attained uniquely at `n = 9,676,800`.
There are `53` record values of `n` (running maxima), from `n=1` (`g=2`)
to `9,676,800`. For `n ≤ 10^6`: max `2008` at `n = 967,680`.

Number of `n ≤ 10^7` with `g(n)>0`: `1,634,372`.

This is a finite computational census only; it does not address the
asymptotic question of Erdős #821.

## Files

- `code/sieve_phi.c` — main census: classic totient sieve to M=60,000,000,
  counts g(n) for n ≤ 10^7.
- `code/verify_sieve.c` — independent linear-sieve recomputation.
- `results/g_1e7.bin` — full distribution g(0..10^7) as uint16 LE (20,000,002 bytes).
- `results/g_1e6.txt` — OEIS-style `n g(n)` for n=1..10^6 (prefix).
- `results/records_1e7.txt` — 53 running-maximum records (n, g(n)).
- `results/summary_1e7.json`, `results/summary_1e6.txt` — machine-readable summaries.
- `verify.py` — independent verification (OEIS prefix, 1e6 text, records,
  argmax, independent linear sieve, negative control).
- `body.txt` — submission text.
- `logs/` — command logs and source snapshots.
- `manifest.sha256` — SHA-256 of every other file.

## Method

1. Classic totient sieve: `phi[i]=i`; for each prime `p`, for multiples `j`,
   `phi[j] -= phi[j]/p`. Up to M = 60,000,000.
2. Completeness: every `m` with `φ(m) ≤ 10^7` satisfies `m ≤ 58,198,140`
   (observed maximum; ≤ 60,000,000), so sieving to 60,000,000 is exact.
   This agrees with the published bound 58,471,317.
3. Count `g[n]++` for each `m` with `φ(m)=n ≤ 10^7`.
4. Independent verification with a linear sieve (different algorithm) gives
   zero mismatches over all 10,000,001 entries.

Timing (nice -n 10, single thread): main sieve 2.29 s; independent verifier
~? s. Memory ~280 MB.

## Verification

- `verify.py` checks OEIS A014197 prefix 1..10,000 byte-for-byte.
- Checks 1e6 text file against binary prefix.
- Checks records list equals running maxima.
- Runs independent linear-sieve verifier: 0 mismatches.
- Negative control: tampered binary is detected.

## Limitations

- Finite range n ≤ 10^7 only; no asymptotic statement.
- g(n) counts m with φ(m)=n; completeness bound covers all such m.
- No Lean formalization.
