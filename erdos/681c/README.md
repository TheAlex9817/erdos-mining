# Erdős Problem #681 — computational census to 3·10^8 (681c)

## Claim

For each integer `n` in `1 <= n <= 3*10^8`, we determined whether there exists
`k >= 1` such that `n+k` is composite and its least prime factor `p(n+k)`
satisfies `p(n+k) > k^2`. This extends our prior packages `erdos/681`
(`N = 10^8`) and `erdos/681b` (`N = 2*10^8`) by 1.5x.

Result summary:

- Range checked: `1 <= n <= 300,000,000`
- `n` with a witness: `298,802,281`
- Exceptions (no witness): `1,197,719`
- Largest exception: `299,999,536`
- Maximum minimal witness `k`: `129`, at `n = 284,422,012` (`m = 284,422,141`)
- Prefix `n <= 2*10^8` exceptions match `erdos/681b` exactly (968,341).
- New range `(2e8, 3e8]`: 229,378 new exceptions; new maximum minimal `k`
  is 129 (previous maximum 117 at n = 189,585,100 in 681b).
- Occurrences of new large minimal `k` (whole range): 119:451, 121:660,
  123:98, 125:106, 127:97, 129:4.

## Exact definition checked

For integer `n >= 1` and `k >= 1`, let `m = n+k`. We need:

1. `m` composite.
2. `p(m) > k^2`, where `p(m)` is the least prime factor of `m`.

A search can stop once `k^4 >= n+k`: for composite `m`, `p(m) <= sqrt(m)`,
so `p(m) > k^2` implies `k^4 < n+k`.

## Method

- Smallest-prime-factor sieve up to `N + 300` with `N = 3*10^8`
  (`code/scan_3e8.py`, Python `array('I')`; sieve 133.5 s at 2e8 scale).
- For each `n`: if `n+1` composite, `k = 1`; else scan `k = 2,3,...` while
  `k^4 < n+k`, checking composite `m = n+k` with `spf(m) > k^2`; if none,
  record `n` as an exception.
- Total runtime 570.73 s (elapsed 571.61 s), max RSS 1,231,260 KB (1.23 GB),
  single thread, nice 10 (`logs/scan_3e8.log`).
- Stored full exception list and distribution of minimal `k`.

## Results

- `results/exceptions_3e8.json`: 1,197,719 exception integers.
- `results/scan_3e8_summary.json`: counts, 60 checkpoints every 5·10^6,
  distribution of minimal k, max witness.
- `results/reference_2e8_exceptions.json`,
  `results/reference_2e8_summary.json`: `erdos/681b` reference data.

Checkpoints: `n = 2*10^8` has 968,341 exceptions (matches prior), final
1,197,719 at `n = 3*10^8`.

## Independent verification

`code/verify.py` (`logs/verify.log`, ALL CHECKS PASSED, 6.05 s, 171 MB):
- `checked_n + num_exceptions = N`; exception list sorted, length matches.
- Prefix `n <= 2*10^8` exception list equals `erdos/681b` exactly (968,341).
- All 60 checkpoints (every 5·10^6) match exception count and last exception;
  overlapping checkpoints with 681b also match.
- Distribution of minimal k sums to `checked_n`; max k = 129.
- Max-k witness at `n = 284,422,012`: independently recomputed minimal k via
  trial division, matching k = 129 and satisfying `p(m) > k^2`.
- 60 random new exceptions (`n > 2*10^8`): independent no-witness confirmation.
- 150 random n in `(2e8, 3e8]`: independent minimal-k computation matches
  membership in exception list, 0 mismatches.
- Positive controls: `min_k(3)=1`, `min_k(1)=None`.

## Limitations

- Computational, not a proof; exceptions persist to 3·10^8.
- Only minimal k distribution stored, not a full k(n) table.
- Package stores the exception list (1,197,719 integers, ~12 MB JSON).

## Context / novelty

- Problem: https://www.erdosproblems.com/681
- Related OEIS variant: https://oeis.org/A389680 (definition with `i > 1`)
- Prior: `erdos/681` to 10^8 with 659,858 exceptions; `erdos/681b` to 2·10^8
  with 968,341 exceptions.
- No published `k >= 1` census to 3·10^8 was found for the problem-statement
  version. New: exact exception list to 3·10^8, 1,197,719 exceptions, max
  minimal witness k = 129 at n = 284,422,012.
