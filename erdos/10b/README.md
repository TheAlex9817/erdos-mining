# Erdős Problem #10 / OEIS A387053 — computational extension to 10^8

## Claim

Partial computational result: exact values of `a(n)` for `n = 2..100,000,000` under the OEIS A387053 definition, extending the documented OEIS b-file range `n = 2..10001`. No value `a(n) >= 4` occurs in this range; every value is `0, 1, 2,` or `3`. The maximal value remains `3`, first occurring at `n = 906`.

## Definition

`a(n)` is the least `k >= 0` such that `n` is the sum of a prime and `k` powers of `2`. Equivalently, `a(n) = 0` if `n` is prime, otherwise

`a(n) = min_{prime p <= n} popcount(n - p)`,

where `popcount(m)` is the number of `1`s in the binary expansion of `m`. Powers may repeat in an arbitrary representation, but repetitions are never needed in an optimal representation.

## Documented frontier (verified 2026-12-25)

- OEIS A387053: https://oeis.org/A387053
- OEIS b-file (David A. Corneth): https://oeis.org/A387053/b387053.txt — 10,000 data lines, `n = 2..10001`, with `a(10001) = 2`.
- Erdős problem #10: https://www.erdosproblems.com/10
- Johnston–Trudgian: https://arxiv.org/abs/2605.17825 (on GRH, `a(2n) <= 6` for all but finitely many `n`).
- Fresh check on 2026-12-25 found no published table beyond `n = 10001` for A387053.

## Method

- Exact prime sieve (Sieve of Eratosthenes) up to `N = 10^8`.
- For each `n`, `a(n)` is obtained from the prime/powers-of-two characterization above.
- Implemented in C (`code/compute_a.c`), compiled with `gcc -O2 -fopenmp`, run with `nice -n 10` and two threads.
- No probable-prime tests are used in the sieve range; primality is exact.
- Results are stored as a packed 2-bit array (`results/a387053_n2_to_100000000.packed`): each entry for `n` occupies two bits, in little-endian bit order within each byte. Values `0..3` are stored directly.

## Exact results (n = 2..100,000,000)

Counts:
- `a(n) = 0`: 5,761,455
- `a(n) = 1`: 46,473,990
- `a(n) = 2`: 44,238,537
- `a(n) = 3`: 3,526,017
- `a(n) >= 4`: 0

Maximal value: `3`. First occurrence `n = 906` (witness: `906 = 137 + 512 + 256 + 1`). No new maximum value occurs beyond the prior range.

New range beyond the documented frontier: `n = 10002..100,000,000`.

## Independent verification

- `independent_verification/verify.py` decodes the packed table, recomputes counts and maxima, checks the prefix `n = 2..10001` against the OEIS b-file, checks the prefix `n = 2..10,000,000` against the prior table, and independently recomputes `a(n)` for a sample of at least 500 positions using deterministic Miller-Rabin primality.
- The sample includes boundary positions, new-range positions, random positions, and positions with `a(n) = 3`.
- Verification result: 0 mismatches in all checks.

## Limitations

- This is a finite computation, not a proof for all large integers.
- The range is `n <= 10^8`; no claim is made for `n > 10^8`.
- All values resolved with `k <= 3`, so no larger `k` was needed.

## Novelty statement

This provides a new, independently verified exact table extending OEIS A387053 from `n = 10001` to `n = 10^8`, with counts and maximal value `k = 3`. It is a computational extension, not a solution to Erdős problem #10.
