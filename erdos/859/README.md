# Erdős problem #859 — exact finite counts/densities for t = 1..50, N ≤ 10^6 (computational partial)

## Claim (partial)

For the set `A_t = { n >= 1 : t is a sum of distinct positive divisors of n }`
and `t = 1..50`, this package records exact integer finite counts

```
A_t(N) = #{1 <= n <= N : n in A_t},    d_t(N) = A_t(N) / N
```

at `N = 10^5` and `N = 10^6`, with checkpoint counts at
`N = 10^3, 10^4, 2*10^4, 5*10^4, 10^5, 2*10^5, 5*10^5, 10^6`.
All counts are computed exactly, and the limiting rational densities `d_t`
are recomputed independently and match the published table on
`erdosproblemaday.com/report/859` (50/50 exact fractions and 50/50 minimal
LCM-antichain sizes).

This is a finite computational package, not a resolution of the asymptotic
question. The Erdős problem #859 question (`d_t ~ c_1 / (log t)^{c_2}`) remains
unsettled by this work.

## Key numbers

| t | exact rational d_t | A_t(10^5) | d_t(10^5) | A_t(10^6) | d_t(10^6) |
|---|---|---|---|---|---|
| 1 | 1 | 100000 | 1 | 1000000 | 1 |
| 2 | 1/2 | 50000 | 1/2 | 500000 | 1/2 |
| 45 | 121471016290297/436092044389001 | 27960 | 699/2500 | 278506 | 139253/500000 |
| 50 | 993258048983311/3533849325221215 | 28180 | 1409/5000 | 281160 | 7029/25000 |

The minimum finite count over `1 <= t <= 50` is at `t = 45` for both
`N = 10^5` (27960) and `N = 10^6` (278506); this is also the unique minimum
of the limiting rational densities `d_t`. Full tables are in `results/`.

## Live frontier checked 2026-12-25

All fetched URLs, byte sizes, SHA-256 hashes, and parse results are in
`results/live_sources.json`; parse output is in `logs/live_checks.log`.

- `https://mathmining.xyz`: parsed `const RAW` (1712 rows) and `const NOORIG`
  (160 keys). Problem 859 has **0 rows**, is **not** in `NOORIG`, and has
  **0** `thealex9817` ruby rows (91 `thealex9817` rows exist globally).
- `https://www.erdosproblems.com/859`: statement present; cites [Er70];
  page last edited 2026-12-20; formalised statement yes (link to
  `FormalConjectures/ErdosProblems/859.lean`); **no OEIS links**; one proof
  claim recorded, and the page notes an unverified formalisation claiming a
  counterexample.
- `https://erdosproblemaday.com/problem/859`: status **OPEN** (community
  database updated 2025-08-31); links the Lean formalisation and its working
  report `/report/859` (dated 2026-07-28), which publishes the exact rational
  `d_t` table for `t = 1..50` together with an exact finite-union/LCM
  reduction and a Weingartner lower bound. The forum `proof-claims` thread has
  one unverified claim posted by conjectures.io (submitted 2026-09-27).
- OEIS: no OEIS sequence is linked from erdosproblems.com/859. Three OEIS
  searches (saved JSON in `/tmp/opencode/859/live`, results in
  `results/live_sources.json`) returned related sequences such as A005153
  (practical numbers), A119347, A030057, but no sequence for `d_t` or
  `A_t(N)`.

## Method

`code/compute_counts.py`:

1. For each `n <= N`, build a 50-bit mask of divisors `d <= 50` by a sieve.
2. Run a 50-bit subset-sum DP over those divisors (only divisors `<= t <= 50`
   can contribute to a sum equal to `t`).
3. Increment `A_t(N)` for every reachable `t = 1..50`, snapshotting exact
   counts at all checkpoints.

`independent_verification/verify_counts.py` (independent implementation):

1. Enumerate all distinct-part partitions of each `t = 1..50`
   (31582 partitions total).
2. Reduce their LCMs to the divisibility-minimal antichain `M_t`.
3. Expand the exact union of multiples by compressed inclusion–exclusion
   (max 139700 LCM terms at `t = 50`) and evaluate exact counts
   `sum_l coeff[l] * floor(N/l)` at every checkpoint, plus exact rational
   densities using a common denominator.
4. Compare all counts with the main sweep, all exact densities and `|M_t|`
   with the live report table, and independently recompute `A_t(10^5)` by
   direct per-`n` divisor scanning with a boolean subset-sum array.

## Reproduction

Run from the package root:

```bash
nice -n 10 env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
  NUMEXPR_NUM_THREADS=1 python3 code/compute_counts.py --nmax 1000000 --tmax 50
nice -n 10 env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
  NUMEXPR_NUM_THREADS=1 python3 independent_verification/verify_counts.py
```

Observed resources: main sweep 12.41 s wall, 41,308 KB max RSS;
independent verification 31.14 s wall, 59,440 KB max RSS. No file exceeds
100 MB.

## Files

- `README.md`, `body.txt` — summary and claim.
- `code/compute_counts.py` — main exact count sweep.
- `code/check_live_sources.py` — live-source parser/frontier record.
- `independent_verification/verify_counts.py` — independent verification.
- `results/counts_checkpoints.tsv` — all checkpoint counts/densities.
- `results/counts_N100000.tsv`, `results/counts_N1000000.tsv` — exact target tables.
- `results/exact_densities.tsv`, `results/empirical_vs_exact.tsv` — limit comparison.
- `results/live_sources.json` — frontier URLs/hashes/parse.
- `results/summary.json` — run summary.
- `logs/` — commands and outputs.
- `manifest.sha256` — SHA-256 manifest of all package files.

## Limitations

This package proves only exact finite counts and exact per-`t` rational
densities for `t <= 50`. It gives no asymptotic result, no uniformity in `t`,
and no new claim about the infinitude/behaviour of `d_t`; values beyond
`N = 10^6` and `t = 50` were not computed. The unverified external
formalisation claim was not checked.

claim=partial
