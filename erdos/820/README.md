# Erdős #820 — exact census of H(n)=3 for n ≤ 200,000

## Claim

`H(n)` is the least integer `l` such that some `2 ≤ k < l` satisfies
`gcd(k^n − 1, l^n − 1) = 1`. Hence `H(n) = 3` exactly when
`gcd(2^n − 1, 3^n − 1) = 1`.

This package gives the exact list of all `n ≤ 200,000` with `H(n) = 3`:
**78,001 values** in `results/hn3_list_1_200000.txt` (largest
`199,999`). It extends the published VERIFIED submission `e45o98`
(David Balsa, 2026-12-24), which lists the `39,355` values up to
`100,000`; that prefix is reproduced byte-for-byte.

Counts: `47` (n≤100), `430` (n≤1,000), `4,089` (n≤10,000), `19,885`
(n≤50,000), `39,355` (n≤100,000), `58,729` (n≤150,000),
`78,001` (n≤200,000). Largest gap in 1..200,000: `18`
(`83,409`–`83,427`). This is a finite computational result only; it does
not address whether `H(n)=3` infinitely often or the growth of `H(n)`.

## Files

- `code/census820.py` — main exact census: small-prime witness sieve +
  exact GMP gcd for unmarked n (GMP via ctypes; no gmpy2 required).
- `code/direct_gcd.py` — independent straight GMP gcd pass over every
  n, no sieve.
- `code/summarize.py` — builds `results/counts.json` and summary stats.
- `results/hn3_list_1_200000.txt` — full sorted list of n with H(n)=3.
- `results/excluded_witnesses_1_200000.tsv` — certificates for every
  excluded n: `small_prime` with witness p, or `exact_gcd`.
- `results/direct_hn3_1_200000.txt` — list from the independent direct
  GMP recomputation (must equal the main list).
- `results/counts.json` — machine-readable summary.
- `results/ref_published_good_100000.txt` — e45o98 `good.txt` (SHA-256
  `b245866177d6fa447b51cf29915117d0eb0a66af68c3539534305819a35eea28`).
- `results/ref_oeis_b263647.txt` — OEIS A263647 b-file (10,000 terms,
  last 24,898, fetched 2026-12-25).
- `results/ref_jartox_H820_10000.txt` — jartox11 `H820.txt` (H(n) table
  for n ≤ 10,000, fetched 2026-12-25).
- `verify.py` — independent checks (prefix count/list, OEIS, jartox,
  certificates, direct gcd samples, negative controls).
- `body.txt` — submission text.
- `logs/` — real command logs (frontier check, workers, direct pass,
  verify, summary).
- `manifest.sha256` — SHA-256 of every other file.

## Method

1. For every odd prime `p ≤ 200,000` (`p ≠ 3`), compute
   `ord_p(2)`, `ord_p(3)`, and `L_p = lcm(ord_p(2), ord_p(3))`.
   Extra: `p | 2^n−1` iff `ord_p(2) | n`, same for 3. Every multiple
   `n` of `L_p` has `p | gcd(2^n−1, 3^n−1) > 1`, so it is excluded
   with explicit prime witness `p`. This marks `60,061` n ≤ 100,000 and
   `59,093` n in `100,001..200,000`.
2. For every unmarked n, compute `gcd(2^n−1, 3^n−1)` exactly with GMP.
   `gcd = 1` gives H(n)=3; `gcd > 1` gives an `exact_gcd` entry.
3. Recompute the whole range independently with `code/direct_gcd.py`
   (no sieve, direct GMP gcd for every n).

Timing and resources (all runs `nice -n 10`, at most 2 concurrent
processes, <4 GB memory):
- Main census, two concurrent workers: `1..100000` 79.78 s
  (60,061 sieve marks, 39,939 exact GMP gcds); `100001..200000`
  335.93 s (59,093 sieve marks, 40,907 exact GMP gcds). Wall ~336 s.
- Independent direct GMP pass: `1..100000` 184.5 s;
  `100001..200000` 941.6 s.
- `verify.py`: ~10.3 s.

## Verification performed

- `verify.py` asserts prefix `n ≤ 100,000` count equals `39,355` and the
  prefix set equals `e45o98`'s published list byte-for-byte (reference
  SHA-256 checked).
- First 10,000 entries equal OEIS A263647 b-file values.
- For `n ≤ 10,000`, the H(n)=3 subset (`4,089` entries) equals the
  `H(n)=3` column of jartox11's `H820.txt` (wbvbxg).
- Every excluded n is covered: `119,154` by an explicit prime witness
  `p ≤ 200,000` (verified by `pow(2,n,p)=pow(3,n,p)=1`), and
  `2,845` by exact GMP gcd > 1.
- Pure-Python literal `math.gcd((1<<n)-1, pow(3,n)-1)` agrees for all
  `n ≤ 3,000` and for a deterministic sample across `1..200,000`
  (good/bad, endpoints, large n).
- Independent direct GMP list is identical to the main list.
- Negative controls: duplicate, reorder, dropped good n, added bad n
  are all rejected.

## Limitations

- Finite range `n ≤ 200,000` only; no statement about infinitude or
  asymptotics; problem remains open.
- Only membership `H(n)=3` is computed, not `H(n)` or least `k` when
  `H(n) > 3`.
- Coprime n have no short certificate; the good side relies on exact
  GMP gcd computations in two separate programs and pure-Python sample
  checks. The bad side beyond the 119,154 small-prime witnesses relies
  on exact GMP gcd > 1 records plus the direct pass.
- The jartox comparison checks only the `H(n)=3` column (not the full
  `H(n)`/`k(n)` table).

## Frontier and novelty check (2026-12-25)

- Problem: https://erdosproblemaday.com/problem/820 — OPEN, updated
  2025-08-31; attempts listed: e45o98 (David Balsa, VERIFIED,
  2026-12-24) and wbvbxg (jartox11, VERIFIED, 2026-12-23).
- https://mathmining.xyz RAW (fetched 2026-12-25) has exactly those two
  `|820|` submission rows, both VERIFIED; zero `thealex9817` rows on
  820.
- OEIS A263647 b-file: 10,000 terms, last `a(10000)=24,898`
  (https://oeis.org/A263647/b263647.txt).
- Novelty: extends the submitted/certified exact range from `100,000`
  to `200,000`, adding `38,646` new terms beyond the published
  100,000 list; exact prefix matches the published VERIFIED list.
  Dated search result, not a priority claim.

## Reproduce

```bash
python3 verify.py
python3 code/summarize.py
# or rebuild (uses <=2 processes, nice -n 10):
python3 code/census820.py --start 1 --end 100000 --witness-limit 200000 \
  --good-out results/part1.txt --excluded-out /tmp/excl1.tsv
python3 code/census820.py --start 100001 --end 200000 --witness-limit 200000 \
  --good-out results/part2.txt --excluded-out /tmp/excl2.tsv
python3 code/direct_gcd.py --start 1 --end 200000 --out results/direct_hn3_1_200000.txt
```
