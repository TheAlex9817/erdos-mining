# Erdős problem #961 (OEIS A213253) — verified partial result

## Claim

Partial result. For `f(k)` defined below, we computed the exact longest run `L_B(k)`
of consecutive integers `> k` with all prime factors `<= k` within `[k+1, 10^8]`
(`B = 10^8`), yielding rigorous lower bounds `f(k) >= L_B(k) + 1` for `k = 269..500`.
This extends the published OEIS table (which stops at `k = 268`) and the prior
submission's lower bounds. We do **not** claim equality with the global `f(k)`,
because a longer run above `10^8` cannot be excluded here.

## Definition and conventions

`f(k)` is the least `n` such that every set of `n` consecutive integers greater than `k`
contains an integer divisible by a prime greater than `k` (i.e. not `(k+1)`-smooth).
Equivalently, `f(k) = L(k) + 1`, where `L(k)` is the maximum length of a run of
consecutive integers `> k` all of whose prime factors are `<= k`.

Indexing matches OEIS A213253: `a(n) = f(n)`.

## Prior frontier

- OEIS A213253 b-file: table `a(n)=f(n)` for `n = 1..268`, from Najman (2011).
  URL: https://oeis.org/A213253 (b-file https://oeis.org/A213253/b213253.txt).
- erdosproblemaday submission gfpgb8 (David Balsa, 2026-12-23, VERIFIED):
  lower bounds `f(269) >= 18` and `f(k) >= 34` for `677 <= k <= 1327`,
  search below `10^9`. URL: https://erdosproblemaday.com/submission/gfpgb8
- Problem statement: https://erdosproblems.com/961 and https://erdosproblemaday.com/problem/961

## Method

1. Sieve the largest prime factor (LPF) for every integer up to bound `B`
   (`B = 10^7` and independently `B = 10^8`), using an increasing-prime sieve
   (each multiple gets overwritten by larger prime divisors, so the final value is
   the largest prime factor).
2. For each `k`, scan the LPF array for the longest run of consecutive integers
   `m > k` with `LPF(m) <= k`. Then `f(k) = run_length + 1`.
3. The search was run twice with different bounds (`10^7`, `10^8`) with identical
   results for `k = 269..500`.

## Certified results (new; bound-limited)

| k range | f(k) lower bound | witness run (smooth numbers) |
|---|---|---|
| 269..442 | 18 | 524..540 (17 numbers) |
| 443..448 | 19 | 1328..1345 (18 numbers) |
| 449..500 | 20 | 888..906 (19 numbers) |

All runs were verified independently by trial division (largest prime factor of each
term `<= k`); immediate neighbors outside each run have a prime factor `> k`,
confirming local maximality.

## Verification

- Prefix check: computed `f(k)` for `k = 1..268` matches the OEIS b-file with
  0 mismatches (see `logs/verify_runs.log`).
- Independent runs: `code/verify_runs.py` recomputes largest prime factors by trial
  division and confirms all terms in the claimed runs are `k`-smooth and the
  bounding neighbors are not.
- Second bound: recomputation up to `10^8` agrees with `10^7` for `k = 269..500`.

## Limitations

- Exhaustiveness is certified only up to `B = 10^8`. There is no proof that no
  longer run exists beyond `10^8`; therefore global exactness of `f(k)` for
  `k > 268` is not claimed. The table lists `L_B(k)+1`, i.e. rigorous lower bounds,
  where `L_B(k)` is the exact maximum run length found in `[k+1, 10^8]`.
- This does not settle Erdős #961; it only extends the exact/partial table.

## Novelty statement

This provides new bound-certified lower bounds `f(k) >= L_B(k)+1` and exact maximal runs within `[k+1,10^8]` for `k = 269..500`,
where previously only `f(269) >= 18` and other lower bounds were known, and the
OEIS table ended at `k = 268`.

## Files

- `code/lpf_sieve.c`, `code/compute_fk.c`: sieve and scan.
- `code/verify_runs.py`: independent verification.
- `results/`: computed CSVs and OEIS b-file copy.
- `logs/`: observed command outputs.
