# Erdős Problem #461 — computational minima of distinct t-smooth components

## Claim

Partial computational result for Erdős #461. For
`f(n,t) = #{ s_t(m) : m in [n+1, n+t] }`, where `s_t(m)` is the largest divisor of `m`
whose prime factors are all `< t` (the `t`-smooth component, counted with multiplicity):

- Exhaustive scan over a full period reproduces the documented minima for `t = 13..17`:
  `t=13: 7 at n=55433`, `t=14: 8 at n=360352`, `t=15: 8 at n=360352`,
  `t=16: 9 at n=360351`, `t=17: 9 at n=2162151`.
  The values for `t = 14..17` agree with backlands420's 24 Dec 2026 submission.
- Partial search over `n < 10^10` for `t = 18..22` finds witnesses achieving
  `f(12252230,18)=10`, `f(73513430,19)=10`, `f(1396755349,20)=11`,
  `f(3491888389,21)=11`, `f(3491888388,22)=12`.
  These are best-found values in the searched range, **not** proven global minima.

## Documented frontier (checked 2026-12-25)

- Problem: https://erdosproblemaday.com/problem/461 and https://www.erdosproblems.com/461
- OEIS: https://oeis.org/A401328 (square array of `f(n,k)`).
- Problem page note: backlands420 (24 Dec 2026) computed exact minima for `t = 14,15,16,17`
  (values 8, 8, 9, 9), extending `t <= 13` with the same period reduction.
- No data for `t >= 18` in the checked sources.

## Method

`code/scan_min.c` scans `n` by blocks of 2^20. For each block it sieves the labels
`min(s_t(m), t)` for `m` in the block plus `t` extra positions, then maintains the
number `f(n,t)` of distinct labels in the sliding window of length `t`.

Labels are capped at `t`. This is exact for the distinct count: if two distinct integers
`m1,m2` in an interval of length `t` had the same smooth component `K = s_t(m1) = s_t(m2)`,
then `K | |m1-m2|`, with `0 < |m1-m2| < t`; hence `K < t`. Therefore two values `>= t`
in the window are always distinct, and capping them at the single label `t` loses nothing
in `f` (the code counts positions with label `>= t` individually).

The function `f(n,t)` is periodic in `n` with period
`Q_t = product_{p < t} p^{ceil(log_p t)}` (large enough to fix all valuations that can
push a smooth component to `>= t`). A scan with `Nlim = 0` covers the full period
`n = 0..Q_t-1` and is exhaustive; `Nlim > 0` truncates the search to `n < Nlim`.

Implementation notes: OpenMP with `OMP_NUM_THREADS=2`, `nice -n 10`, about 2 MB RSS.
Compile with `gcc -O3 -march=native -fopenmp -o code/scan_min code/scan_min.c`.

## Results

See `results/minima.csv` and `logs/scan_summary.txt`.

| t | Q_t | best_f | best_n | status |
|---|---|---|---|---|
| 13 | 64033200 | 7 | 55433 | exhaustive (matches published) |
| 14 | 10821610800 | 8 | 360352 | exhaustive (matches backlands420) |
| 15 | 10821610800 | 8 | 360352 | exhaustive (matches backlands420) |
| 16 | 10821610800 | 9 | 360351 | exhaustive (matches backlands420) |
| 17 | 21643221600 | 9 | 2162151 | exhaustive (matches backlands420) |
| 18 | 6254891042400 | 10 | 12252230 | best-found over n < 1e10 (not exhaustive) |
| 19 | 6254891042400 | 10 | 73513430 | best-found over n < 1e10 (not exhaustive) |
| 20 | 2258015666306400 | 11 | 1396755349 | best-found over n < 1e10 (not exhaustive) |
| 21 | 2258015666306400 | 11 | 3491888389 | best-found over n < 1e10 (not exhaustive) |
| 22 | 2258015666306400 | 12 | 3491888388 | best-found over n < 1e10 (not exhaustive) |

For `t = 18..22`, the table entry is an attained value: `min_n f(n,t) <= best_f`
(not equality).

## Verification

`code/verify_min.py` independently computes `f(n,t)` directly from the definition
(explicit factorization of each `n+1..n+t`, no capping and no period reduction) and
confirms the claimed values at the 10 witness points; see `logs/verify_min.log`:

```
t=13 candidate_n=55433 f(candidate)=7
t=14 candidate_n=360352 f(candidate)=8
...
t=22 candidate_n=3491888388 f(candidate)=12
```

`logs/scan_spot.log` records bounded re-scans that reproduce the witnesses for
`t=14,16,18,19`. Full-period scans for `t=13..17` and `n<10^10` scans for `t=18..22`
are summarized in `logs/scan_summary.txt`.

## Limitations

- `t = 18..22` values are best-found over `n < 10^10`, not proven minima over all `n`.
- The exhaustive `t = 13..17` part only reproduces values already published by others
  (it verifies the method); the new data are the `t = 18..22` witnesses.
- No asymptotic claim and no resolution of Erdős #461.
- Scan runtime logs were summarized at completion; bounded re-runs are included as raw logs.

## Novelty

The `t = 18..22` attained values (with explicit n) are new relative to the checked
2026-12-25 frontier (backlands420's submission covers `t <= 17`; OEIS A401328 gives the
array, not these minima). The submission claims these finite witness values only.
