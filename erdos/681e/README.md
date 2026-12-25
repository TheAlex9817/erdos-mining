# Erdős Problem #681 — computational census to 5·10^8 (681e)

## Claim

For each integer `n` in `1 <= n <= 5*10^8`, we determined whether there exists
`k >= 1` such that `n+k` is composite and its least prime factor `p(n+k)`
satisfies `p(n+k) > k^2`. This extends our prior packages `erdos/681`
(`N = 10^8`), `681b` (2·10^8), `681c` (3·10^8) and `681d` (4·10^8).

- Range checked: `1 <= n <= 500,000,000`
- `n` with a witness: `498,453,032`
- Exceptions (no witness): `1,546,968`
- Largest exception: `499,999,612`
- Maximum minimal witness `k`: `147`, at `n = 472,481,146` (`m = 472,481,293`)
- Prefix `n <= 4*10^8` exceptions match `erdos/681d` exactly (1,386,117).
- New range `(4e8, 5e8]`: 160,851 new exceptions; new maximum minimal `k` is
  147 (previous max 139 in 681d).
- Occurrences of new large minimal k (whole range): 131:1140, 133:1079,
  135:378, 137:323, 139:481, 141:207, 143:115, 145:96, 147:9.

## Exact definition checked

For integer `n >= 1` and `k >= 1`, let `m = n+k`. We need:

1. `m` composite.
2. `p(m) > k^2`, where `p(m)` is the least prime factor of `m`.

A search can stop once `k^4 >= n+k`: for composite `m`, `p(m) <= sqrt(m)`,
so `p(m) > k^2` implies `k^4 < n+k`.

## Method

- Smallest-prime-factor sieve up to `N + 300` with `N = 5*10^8`
  (`code/scan_5e8.py`, Python `array('I')`).
- For each `n`: if `n+1` composite, `k = 1`; else scan `k = 2,3,...` while
  `k^4 < n+k`, checking composite `m = n+k` with `spf(m) > k^2`; if none,
  record `n` as an exception.
- Total runtime 1008.46 s (elapsed 1010.72 s), max RSS 2,017,024 KB (~1.92 GB),
  single thread, nice 10 (`logs/scan_5e8.log`).
- Stored full exception list and distribution of minimal `k`.

## Results

- `results/exceptions_5e8.json`: 1,546,968 exception integers.
- `results/scan_5e8_summary.json`: counts, 100 checkpoints every 5·10^6,
  distribution of minimal k, max witness.
- `results/reference_4e8_exceptions.json`,
  `results/reference_4e8_summary.json`: `erdos/681d` reference data.
- Checkpoint n=4·10^8 has 1,386,117 exceptions (matches prior), final
  1,546,968 at n=5·10^8.

## Independent verification

`code/verify.py` (`logs/verify.log`, ALL CHECKS PASSED, 23.37 s, 254 MB):
- `checked_n + num_exceptions = N`; exception list sorted, length matches.
- Prefix `n <= 4*10^8` exception list equals `erdos/681d` exactly (1,386,117).
- All 100 checkpoints match exception count and last exception; overlapping
  checkpoints with 681d also match.
- Distribution of minimal k sums to `checked_n`; max k = 147.
- Max-k witness at `n = 472,481,146`: independently recomputed minimal k via
  trial division, matching k = 147 and satisfying `p(m) > k^2`.
- 60 random new exceptions (`n > 4*10^8`): independent no-witness confirmation.
- 150 random n in `(4e8, 5e8]`: independent minimal-k computation matches
  membership in exception list, 0 mismatches.
- Positive controls: `min_k(3)=1`, `min_k(1)=None`.

## Limitations

- Computational, not a proof; exceptions persist to 5·10^8.
- Only minimal k distribution stored, not a full k(n) table.
- Exception list is 1,546,968 integers (~16 MB JSON).

## Context / novelty

- Problem: https://www.erdosproblems.com/681
- Related OEIS variant: https://oeis.org/A389680 (definition with `i > 1`)
- Prior: `erdos/681` (1e8), `681b` (2e8), `681c` (3e8), `681d` (4e8).
- New: exact exception list to 5·10^8, 1,546,968 exceptions, max minimal
  witness k = 147 at n = 472,481,146.
