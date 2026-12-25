# Erdős Problem #681 — computational census to 2·10^8 (681b)

## Claim

For each integer `n` in `1 <= n <= 2*10^8`, we determined whether there exists
`k >= 1` such that `n+k` is composite and its least prime factor `p(n+k)`
satisfies `p(n+k) > k^2`. This extends our prior package `erdos/681`
(`N = 10^8`) by 2x.

Result summary:

- Range checked: `1 <= n <= 200,000,000`
- `n` with a witness: `199,031,659`
- Exceptions (no witness): `968,341`
- Largest exception: `199,999,672`
- Maximum minimal witness `k`: `117`, at `n = 189,585,100` (`m = 189,585,217`)
- Prefix `n <= 10^8` exceptions match `erdos/681` exactly (659,858).

## Exact definition checked

For integer `n >= 1` and `k >= 1`, let `m = n+k`. We need:

1. `m` composite.
2. `p(m) > k^2`, where `p(m)` is the least prime factor of `m`.

A search can stop once `k^4 >= n+k`: for composite `m`, `p(m) <= sqrt(m)`,
so `p(m) > k^2` implies `k^4 < n+k`.

## Method

- Smallest-prime-factor sieve up to `N + 300` with `N = 2*10^8`
  (`code/scan_2e8.py`, Python `array('I')`; sieve 133.5 s).
- For each `n`: if `n+1` composite, `k = 1`; else scan `k = 2,3,...` while
  `k^4 < n+k`, checking composite `m = n+k` with `spf(m) > k^2`; if none,
  record `n` as an exception.
- Total runtime 403.52 s, single thread, nice 10 (`logs/scan_2e8.log`).
- Stored full exception list and distribution of minimal `k`.

## Results

- `results/exceptions_2e8.json`: 968,341 exception integers.
- `results/scan_2e8_summary.json`: counts, checkpoints every 5·10^6,
  distribution of minimal k, max witness.
- `results/reference_exceptions_1e8.json`,
  `results/reference_summary_1e8.json`: `erdos/681` reference data.

Checkpoints: `n = 10^8` has 659,858 exceptions (matches prior), `n = 1.5*10^8`
has 797,131 (from checkpoint table), final 968,341.

## Independent verification

`code/verify.py` (`logs/verify.log`, ALL CHECKS PASSED):
- `checked_n + num_exceptions = N`; exception list sorted, length matches.
- Prefix `n <= 10^8` exception list equals `erdos/681` exactly (659,858).
- All 40 checkpoints (every 5·10^6) match exception count and last exception.
- Distribution of minimal k sums to `checked_n`; max k = 117.
- Max-k witness at `n = 189,585,100`: independently recomputed minimal k via
  trial division, matching k = 117 and satisfying `p(m) > k^2`.
- 60 random new exceptions (`n > 10^8`): independent no-witness confirmation.
- 150 random n in `(10^8, 2*10^8]`: independent minimal-k computation matches
  membership in exception list, 0 mismatches.
- Positive controls: `min_k(3)=1`, `min_k(1)=None`.

## Limitations

- Computational, not a proof; exceptions persist to 2·10^8.
- Only minimal k distribution stored, not a full k(n) table.
- Package stores the exception list (968,341 integers, ~9.8 MB JSON).

## Context / novelty

- Problem: https://www.erdosproblems.com/681
- Related OEIS variant: https://oeis.org/A389680 (definition with `i > 1`)
- Prior: `erdos/681` to 10^8 with 659,858 exceptions.
- No published `k >= 1` census to 2·10^8 was found for the problem-statement
  version. New: exact exception list to 2·10^8, 968,341 exceptions, max
  minimal witness k = 117 at n = 189,585,100.
