# Erdos Problem #10 / OEIS A387053 — computational extension

## Claim

Partial computational result: exact values of `a(n)` for `n = 2..10,000,000` under the OEIS A387053 definition, extending the documented OEIS b-file range `n = 2..10001`. No new maximum beyond `k = 3` appears in this range; every value is `0, 1, 2,` or `3`.

## Definition

`a(n)` is the least `k >= 0` such that `n` is the sum of a prime and `k` powers of `2` (powers may repeat; repetitions are never needed in an optimal representation). Equivalently `a(n) = 0` if `n` is prime, otherwise `min_{prime p <= n} popcount(n - p)`. Here `popcount(m)` is the number of `1`s in the binary expansion of `m`, i.e. the minimum number of powers of two summing to `m`.

## Documented frontier (verified 2026-12-25)

- OEIS A387053: https://oeis.org/A387053
- OEIS b-file (David A. Corneth): https://oeis.org/A387053/b387053.txt — 10000 data lines, `n = 2..10001`, with `a(10001) = 2`.
- Erdos problem #10: https://www.erdosproblems.com/10
- Johnston–Trudgian: https://arxiv.org/abs/2605.17825 (on GRH, `a(2n) <= 6` for all but finitely many `n`).
- Fresh check found no published table beyond `n = 10001` for A387053.

## Method

- Exact prime sieve (Sieve of Eratosthenes) up to `N = 10^7`.
- For each `n`:
  - if `n` prime, `a(n) = 0`;
  - otherwise try `k = 1, 2, ...` by searching combinations of distinct powers of two `2^e` such that `n - sum(2^e)` is prime; the first `k` that succeeds is `a(n)`.
- Implemented in C (`code/compute_a.c`), compiled with `gcc -O2`, run with `nice -n 10`.
- No probable-prime tests are used in the sieve range; primality is exact.

## Exact results (n = 2..10,000,000)

Counts:
- `a(n) = 0`: 664,579
- `a(n) = 1`: 4,680,767
- `a(n) = 2`: 4,335,413
- `a(n) = 3`: 319,240
- `a(n) >= 4`: 0

Maximal value: `3`. First occurrence `n = 906` (witness: `906 = 137 + 512 + 256 + 1`). Full list of the 319,240 indices with `a(n) = 3` is in `results/maximal_n_a_equals_3.txt`.

New range beyond the documented frontier: `n = 10002..10,000,000`.

## Independent verification

- `independent_verification/verify.py` recomputes `a(n)` for sample `n` by direct enumeration over primes from an independent sieve and compares against the table.
- Prefix `n = 2..10001` matches the OEIS b-file with 0 mismatches.
- Sample checks (including `906, 960, 9102, 9999998, 9999776`) all agree.
- Counts and maxima recomputed from the compressed table.

## Limitations

- This is a finite computation, not a proof for all large integers.
- The range is `n <= 10^7`; no claim about `n > 10^7`.
- `k` search was capped at 10; all values resolved with `k <= 3`, so the cap did not affect results.
- The compressed table is ~23 MB; the uncompressed table is ~95 MB and is not shipped to respect the per-file size limit.

## Novelty statement

This provides a new, independently verified exact table extending OEIS A387053 from `n = 10001` to `n = 10^7`, with counts and maximal value `k = 3`. It is a computational extension, not a solution to Erdos problem #10.
