# Erdős Problem #681 — computational census to 4·10^8 (681d)

## Claim

For each integer `n` in `1 <= n <= 4*10^8`, we determined whether there exists
`k >= 1` such that `n+k` is composite and its least prime factor `p(n+k)`
satisfies `p(n+k) > k^2`. This extends our prior packages `erdos/681`
(`N = 10^8`), `erdos/681b` (`N = 2*10^8`) and `erdos/681c` (`N = 3*10^8`).

Result summary:

- Range checked: `1 <= n <= 400,000,000`
- `n` with a witness: `398,613,883`
- Exceptions (no witness): `1,386,117`
- Largest exception: `399,998,460`
- Maximum minimal witness `k`: `139`, at `n = 377,175,102` (`m = 377,175,241`)
- Prefix `n <= 3*10^8` exceptions match `erdos/681c` exactly (1,197,719).
- New range `(3e8, 4e8]`: 188,398 new exceptions; new maximum minimal `k`
  is 139 (previous maximum 129 at n = 284,422,012 in 681c).
- Occurrences of new large minimal k (whole range): 115:3040, 121:2499,
  119:1447, 117:1180, 127:1043, 125:672, 123:462, 131:313, 133:299,
  129:236, 135:65, 137:34, 139:30.

## Exact definition checked

For integer `n >= 1` and `k >= 1`, let `m = n+k`. We need:

1. `m` composite.
2. `p(m) > k^2`, where `p(m)` is the least prime factor of `m`.

A search can stop once `k^4 >= n+k`: for composite `m`, `p(m) <= sqrt(m)`,
so `p(m) > k^2` implies `k^4 < n+k`.

## Method

- Smallest-prime-factor sieve up to `N + 300` with `N = 4*10^8`
  (`code/scan_4e8.py`, Python `array('I')`).
- For each `n`: if `n+1` composite, `k = 1`; else scan `k = 2,3,...` while
  `k^4 < n+k`, checking composite `m = n+k` with `spf(m) > k^2`; if none,
  record `n` as an exception.
- Total runtime 646.96 s (elapsed 647.87 s), max RSS 1,628,644 KB (1.63 GB),
  single thread, nice 10 (`logs/scan_4e8.log`).
- Stored full exception list and distribution of minimal `k`.

## Results

- `results/exceptions_4e8.json`: 1,386,117 exception integers.
- `results/scan_4e8_summary.json`: counts, 80 checkpoints every 5·10^6,
  distribution of minimal k, max witness.
- `results/reference_3e8_exceptions.json`,
  `results/reference_3e8_summary.json`: `erdos/681c` reference data.

Checkpoints: `n = 3*10^8` has 1,197,719 exceptions (matches prior), final
1,386,117 at `n = 4*10^8`.

## Independent verification

`code/verify.py` (`logs/verify.log`, ALL CHECKS PASSED, 7.22 s, 239 MB):
- `checked_n + num_exceptions = N`; exception list sorted, length matches.
- Prefix `n <= 3*10^8` exception list equals `erdos/681c` exactly (1,197,719).
- All 80 checkpoints match exception count and last exception; overlapping
  checkpoints with 681c also match.
- Distribution of minimal k sums to `checked_n`; max k = 139.
- Max-k witness at `n = 377,175,102`: independently recomputed minimal k via
  trial division, matching k = 139 and satisfying `p(m) > k^2`.
- 60 random new exceptions (`n > 3*10^8`): independent no-witness confirmation.
- 150 random n in `(3e8, 4e8]`: independent minimal-k computation matches
  membership in exception list, 0 mismatches.
- Positive controls: `min_k(3)=1`, `min_k(1)=None`.

## Limitations

- Computational, not a proof; exceptions persist to 4·10^8.
- Only minimal k distribution stored, not a full k(n) table.
- Package stores the exception list (1,386,117 integers, ~14 MB JSON).

## Context / novelty

- Problem: https://www.erdosproblems.com/681
- Related OEIS variant: https://oeis.org/A389680 (definition with `i > 1`)
- Prior: `erdos/681` (1e8, 659,858 exceptions), `erdos/681b` (2e8, 968,341),
  `erdos/681c` (3e8, 1,197,719).
- No published `k >= 1` census to 4·10^8 was found for the problem-statement
  version. New: exact exception list to 4·10^8, 1,386,117 exceptions, max
  minimal witness k = 139 at n = 377,175,102.
