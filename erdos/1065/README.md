# Erdős #1065 — exact counts of primes of forms `2^k q + 1` and `2^k 3^l q + 1` up to 5×10^11

## Claim

Define

- `A1(x)` = number of primes `p <= x` with `p = 2^k q + 1` for some prime `q` and integer `k >= 0`;
- `A2(x)` = number of primes `p <= x` with `p = 2^k 3^l q + 1` for some prime `q` and integers `k,l >= 0`.

Each prime `p` is counted once, including when it has several representations
(for example `13 = 2^1·3^1·2 + 1 = 2^2·3^0·3 + 1`).

Exact counts at the endpoints (verified in this package):

| x | π(x) | A1(x) | A2(x) |
|---:|---:|---:|---:|
| 10^11 | 4,118,054,813 | 238,497,904 | 496,298,719 |
| 2×10^11 | 8,007,105,059 | 449,955,334 | 935,105,571 |
| 3×10^11 | 11,818,439,135 | 652,799,388 | 1,355,663,713 |
| 4×10^11 | 15,581,005,657 | 850,357,650 | 1,765,022,057 |
| 5×10^11 | 19,308,136,142 | 1,044,065,978 | 2,166,294,977 |

New range strictly above the independently verified `10^11` frontier:
`(10^11, 5×10^11]` contains **15,190,081,329** primes, of which
**805,568,074** are in `A1` and **1,669,996,258** are in `A2`.

Checkpoints at powers of ten `10, ..., 10^11` match the published tables
exactly (see `results/checkpoints.txt` and `results/summary.txt`), including
the site-verified `10^11` row (`2bsg8l`). The previous submission `m7kqt7`
claims a `10^12` row but the site left `10^12` unchecked; this package stops
at `5×10^11` and does **not** verify the `10^12` claim. It extends and
independently checks the claimed interval only up to `5×10^11`.

## Method

### Canonical reduction

For odd prime `p`, write `p - 1 = 2^u m` with `m` odd. Then

`p ∈ A1  ⇔  m = 1 or m is prime.`

(If `p = 2^k q + 1` and `q = 2`, then `m = 1`; if `q` is odd, unique
factorization gives `m = q`. Conversely `m = 1` gives `p = 2^{u-1}·2 + 1`
with `u >= 1`, and prime `m` gives `p = 2^u m + 1`.)

Similarly write `p - 1 = 2^u 3^v r` with `gcd(r,6) = 1`. Then

`p ∈ A2  ⇔  r = 1 or r is prime.`

These are exact `iff` characterizations, so each prime is counted once. Also
`A1 ⊆ A2`; when `v = 0` the two conditions agree, and when `v > 0` only `A2`
can hold (unless `m = 3`, which is already `A1`).

### Implementation

`code/census1065.c` (C, standard libraries + pthreads):

1. Generates base primes up to `sqrt(N)` (57,084 primes for `N = 5×10^11`).
2. Runs a segmented odd-only sieve in parallel over blocks of 524,288 odd
   indices (1,048,576 numbers per block); 476,847 blocks for `N = 5×10^11`.
3. For each prime `p` found, obtains the `{2,3}`-free core `r` of `p-1` and
   classifies it via deterministic Miller–Rabin after trial division by
   primes up to 47. At `N = 5×10^11`, every tested core is `<= 2.5×10^11`;
   the deterministic base sets used are `{2,7,61}` below `4,759,123,141`,
   `{2,13,23,1662803}` below `1,122,004,669,633`, then standard larger-base
   thresholds; the program aborts above `341,550,071,728,321`.
4. Stores per-block counts and prefix-sums them at exact checkpoint
   boundaries. `pi` includes the prime 2 (neither A1 nor A2 contains 2).

Run command (exactly the logged command):

```
gcc -O3 -march=native -funroll-loops -pthread -Wall -Wextra -o code/census1065 code/census1065.c
/usr/bin/time -v nice -n 10 ./code/census1065 500000000000 2 524288 \
  10 100 1000 10000 100000 1000000 10000000 100000000 1000000000 \
  10000000000 100000000000 200000000000 200001000000 300000000000 \
  400000000000 400001000000 500000000000 \
  > logs/census_5e11.out 2> logs/census_5e11.err
```

Resource/time constraints honored: **2 threads**, `nice -n 10`, peak RSS
**25.5 MB** (`VmHWM` 25,544 kB; `/usr/bin/time` max RSS 24,464 kB),
far below 4 GB.

Measured final run: wall **2322.77 s = 38 min 42.77 s**, CPU user
4608.20 s + sys 0.99 s (~198% CPU), exit 0.

2-thread benchmarks before the long run (same binary/options, logs in
`logs/bench_*.out`):

- `N = 10^9`: wall 3.417 s, CPU 6.83 s, peak RSS 2.85 MB; checkpoints at
  `10^8, 10^9` match published counts.
- `N = 10^10`: wall 34.149 s, CPU 68.27 s, peak RSS 3.03 MB; checkpoints at
  `10^9, 10^10` match published counts.

`N = 10^12` was estimated at roughly 60–65 min wall with 2 threads, so the
chosen bound is `5×10^11`.

## What was checked

- **All published checkpoints through `10^11`**: the working report table at
  `10^1..10^8` (π, A1, A2) matches exactly; `10^9` and `10^10` match the
  `m7kqt7` table (site-rechecked through `10^10`); `10^11` matches the
  VERIFIED `2bsg8l` counts (`238,497,904` and `496,298,719`) and the
  `m7kqt7` row.
- **Two independent `10^6`-wide windows in the new range** using a separate
  Python-only implementation (`verify.py`: its own segmented sieve and
  deterministic Miller–Rabin with bases `2,3,5,7,11,13,17`):
  - `(2×10^11, 2×10^11 + 10^6]`: package increment = independent =
    `(π, A1, A2) = (38,357, 2,038, 4,274)`;
  - `(4×10^11, 4×10^11 + 10^6]`: package increment = independent =
    `(37,628, 1,986, 3,991)`.
- **Small brute force up to `10^6`**: independent sieve classification and
  direct enumeration from the defining forms (`p = 2^k q + 1`,
  `p = 2^k 3^l q + 1`, deduplicated by `p`, including `q=2` and `p=3`)
  agree with each other and with the package at `10^1..10^6`.
- **Convention controls**: `p=3` is in both sets; `p=2` is in neither;
  `p=13` is generated by two representations and counted once.
- **Negative controls**: perturbed published and window counts are rejected;
  known composites (including base-2 strong pseudoprime 2047 and 341,
  561, 1105, 3215031751, product 1000003·1000033) are rejected while known
  primes are accepted.
- `python3 verify.py` ends with `ALL CHECKS PASSED` (log:
  `logs/verify.log`).

## Not checked

- No proof or disproof of infinitude of either set; this is finite
  computation only.
- The `m7kqt7` claimed `10^12` row is not reached or verified here; the
  largest bound established by this package is `5×10^11`.
- The full range `(10^11, 5×10^11]` was computed by one C implementation.
  Independent verification covers all published checkpoints through `10^11`,
  brute force to `10^6`, and two `10^6` windows inside the new range; no
  second full-range implementation was run.
- No maximal gaps, exponent/`ν3` distributions, or Bateman–Horn constant
  comparisons were computed.
- No exhaustive literature search beyond the sources listed below.
- Timing measured on a shared 16-CPU host; actual wall time depends on load
  (the 2-thread job was `nice -n 10`).

## Context and novelty

As of **2026-12-25**:

- Problem statement (open): <https://erdosproblemaday.com/problem/1065>.
  The site's working report <https://erdosproblemaday.com/report/1065>
  records exact counts only through `10^8` (`481,051` / `1,021,854`).
- `2bsg8l` (David Balsa, **VERIFIED** 2026-12-24, commit `ad77a9b`):
  <https://erdosproblemaday.com/submission/2bsg8l>,
  repository <https://github.com/davidbp87-droid/erdos-1065-census-1e11>.
  Claims and site-verifies exact counts at `10^11`:
  `238,497,904` and `496,298,719`.
- `m7kqt7` (backlands420, **PARTIAL** 2026-12-23, commit `92fb60d`):
  <https://erdosproblemaday.com/submission/m7kqt7>,
  repository <https://github.com/backlands420/erdos-1065-counts-1e12>.
  Claims counts through `10^12`; the site review rechecked through `10^10`
  and independently reproduced `10^11`, but explicitly did **not** check the
  `10^12` row.
- <https://mathmining.xyz> (raw page parsed 2026-12-25): problem #1065 lists
  only `2bsg8l` (VERIFIED) and `m7kqt7` (PARTIAL); `thealex9817` has no entry
  on #1065.

This package independently reproduces the verified `10^11` frontier and
extends exact computation strictly beyond it to **`5×10^11`** (new range
`(10^11, 5×10^11]`, checkpoints at `2,3,4,5 ×10^11`, plus two independently
cross-checked windows). It does not exceed the unverified `10^12` claim of
`m7kqt7`; within the stated scope it provides the first independently
checked exact counts beyond `10^11` up to `5×10^11`. The infinitude question
remains open.

## Files

- `code/census1065.c` — segmented sieve + canonical classification + deterministic MR.
- `code/census1065` — compiled binary used for the logged runs.
- `results/checkpoints.txt` — full stdout checkpoint table from `logs/census_5e11.out`.
- `results/summary.txt` — compact summary of new-range increments and window agreement.
- `logs/census_5e11.out`, `logs/census_5e11.err` — final run output and `/usr/bin/time -v` log.
- `logs/bench_1e9.out/.err`, `logs/bench_1e10.out/.err` — 2-thread benchmark logs.
- `logs/verify.log` — output of `python3 verify.py` (`ALL CHECKS PASSED`).
- `logs/commands.txt`, `logs/environment.txt`, `logs/progress.txt` — exact commands, environment, progress/constraint note.
- `verify.py` — independent Python verification script (stdlib only).
- `README.md`, `body.txt`, `manifest.sha256`.
