# Erdős #942 — powerful numbers between consecutive squares: exact census and extension beyond 10¹²

## The claim (partial)

Let

- `g(n) = #{powerful m : n² < m < (n+1)²}` (strict open interval; the convention of
  OEIS A119241/A119242 and of the literature),
- `h(n) = #{powerful m : n² ≤ m < (n+1)²} = g(n) + 1` (the live
  erdosproblems.com/942 interval; `n²` is the only endpoint square in it).

This package is a **partial computational** contribution to Erdős problem #942.
The asymptotic `(log n)^c` question remains open; no proof or disproof is claimed.

The new exhaustive computation extends the verified census frontier beyond `10^12`:

1. **Exact exhaustive extension** over `n ∈ [10^12, 1.01×10^12)` (10¹⁰ consecutive
   values of n): exact histogram of `g(n)`/`h(n)`, exact maximum in this interval,
   and every location with `g(n) ≥ 10`.  No `n` in this interval has `g(n) ≥ 14`
   (equivalently no live `h(n) ≥ 15`).  The unique maximum in this interval is `g=12` (`h=13`) at `n=1,008,748,359,127`; three n have `g=11` (`h=12`) and 102 have `g=10` (`h=11`).

2. **Independent reproduction of the full published range to 10¹⁰**:
   single-threaded exact census for `1 ≤ n ≤ 10^10` reproduces the published
   histogram, event count `11,725,636,648`, FNV-1a64 `6b9151e18648cf5f`, and
   SHA-256 `ada4c2a88b29a797c4d0dbb332024cce21475a0cb7174848073ffeab9fd127ee`
   of `(h(1),…,h(10^10))` exactly.  It also independently reproduces the July 2026
   report values through `10^9` (histogram, 1,171,766,332 events, and SHA-256
   `d04a9b29d9b1d18d62aeae6a78be5c5d029039f1f2b12f0f52b935dc2fb9e865`).

3. **Independent record/witness checks**:
   - the 13 powerful integers strictly between `n²` and `(n+1)²` for
     `n = 269,215,142,454` are verified from their published prime factorizations
     (Miller-Rabin, all exponents ≥ 2) and by an independent integer-only
     single-`n` scan that finds exactly those 13 numbers;
   - exact single-`n` scans confirm
     `g(524827)=9`, `g(180469424)=10`, `g(472532614)=11`,
     `g(78102676912)=12`, `g(269215142454)=13`
     (so live `h` values 10, 11, 12, 13, 14 respectively).

## Definitions and normalization

The authoritative erdosproblems.com/942 page (last edited 15 June 2026) currently
writes `[n²,(n+1)²)`, which includes `n²`; OEIS A119241/A119242 and the July 2026
working report use the open interval `(n²,(n+1)²)`.  Since `n²` is powerful and
is the only square in the half-open interval, `h_live(n) = g_open(n) + 1`.
The July 2026 report states this normalization explicitly.  In this package
`g` always means the open-interval count and `h` means the live half-open count;
tables give both.

Every powerful integer has a unique representation `m = a² b³` with `b` squarefree.
For squarefree `b > 1`, `a²b³` is not a square and
`n = floor(sqrt(a²b³)) = floor(a b^{3/2})`.
Thus `g(n)` is the number of pairs `(a,b)` with `b > 1` squarefree and
`floor(a b^{3/2}) = n`.

## Documented frontier and live sources (2026-12-25)

All live checks are in `logs/source_checks.txt` (fetched 2026-12-25 with URLs,
timestamps, HTTP status and SHA-256 hashes).

- **erdosproblems.com/942**: statement uses `[n²,(n+1)²)`, asks for a constant
  `c > 0` with `h(n) < (log n)^{c+o(1)}` and `h(n) > (log n)^{c-o(1)}`
  infinitely often.  Page last edited 15 June 2026; no status shown.
- **OEIS A119241** (powerful numbers between consecutive squares) b-file has
  10,000 terms; **OEIS A119242** (least n with exactly k powerful numbers
  between consecutive squares) b-file has terms `a(0)…a(12)`, ending
  `a(12) = 78,102,676,912`, with comment `a(n) > 10^11 for n >= 13`.
- **erdosproblemaday.com/problem/942**: `OPEN`, database updated 2025-08-31.
  Its new note of 24 December 2026 records the first n with 13 powerful numbers
  strictly between consecutive squares, `n = 269,215,142,454` (new OEIS
  `a(13)`), the only such n below `10^12`, and the full distribution below
  `10^12`; finite data only, asymptotic question untouched.
  - submission `zktpyu` (backlands420, 2026-12-24, PARTIAL, VERIFIED): full
    distribution of `g(n)` for `n < 10^12`, 16 values with `g=12`, 454 with
    `g=11`, unique `g=13` at 269,215,142,454; method `m=a²b³`, C++ segmented
    counter; reviewer reran every n below `10^12`; total powerful numbers
    `2,173,105,517,385 = A118896(24)`.
  - submission `i7tzsg` (David Balsa, 2026-12-25, PARTIAL, VERIFIED):
    `max_{1≤n≤10^10} h(n) = 12`, attained exactly 12 times, first at
    `n = 472,532,614`; histogram and SHA-256/FNV digests; reviewer noted it is
    contained in the larger `zktpyu` computation.
- **erdosproblemaday.com/report/942** (working report, access 2026-07-28):
  exact live `h` census through `10^9`, unique maximum `h=12` at
  `n=472,532,614`, 1,171,766,332 non-square powerful events, histogram and
  SHA-256 digest; explains `h = g + 1`.
- **MathMining** <https://mathmining.xyz>: `const RAW` has 1,712 rows; for
  problem 942 there are two PARTIAL/VERIFIED rows:
  `zktpyu|942|2026-12-24|backlands420|PARTIAL|VERIFIED` (not in NOORIG) and
  `i7tzsg|942|2026-12-25|David Balsa|PARTIAL|VERIFIED` (in NOORIG, note
  "Contenido en un cálculo mayor ya verificado"); 160 NOORIG entries; there is
  **no** `thealex9817` row for problem 942.

## Computation method

Main enumerator `code/h942.cpp` (single thread, nice -n 10, peak RSS ≈ 206 MB
for the 10¹⁰ run and ≈ 303 MB for the extension) processes the requested
`n`-interval in blocks of `S = 10^8` and splits each block at
`Bsmall = floor(S^{2/3})`:

- small `b ≤ Bsmall`: enumerate the exact `a` range for each squarefree `b`;
  propose `n = floor(a·b^{3/2})` in double and recompute exactly with a 128-bit
  integer square root whenever the fractional part is within the guard
  `max(10^-6, 3·10^-15·HI)` of an integer;
- large `b > Bsmall`: because `b^{3/2} > S`, each `b` contributes at most one
  event per block; iterate the small `a` range (`a < n1/S`) and exact integer
  `b` interval, checking squarefreeness and assigning `n` with exact integer
  square root;
- every assigned `n` is range-checked, and out-of-range proposals trigger an
  exact fallback (none remained).

Resource limits obeyed: `nice -n 10`, one thread, peak RSS well below 1 GB,
no file larger than 100 MB; scratch work in `/tmp/opencode/942`.

## Results

### Full range `1 ≤ n ≤ 10^10` (reproduction)

`results/full_1e10_hist.tsv` and `results/full_1e10_records_ge10.tsv`.

| g (open) | h (live) | count | first n |
|---:|---:|---:|---:|
| 0 | 1 | 2,761,687,950 | 1 |
| 1 | 2 | 3,956,387,061 | 2 |
| 2 | 3 | 2,311,741,190 | 5 |
| 3 | 4 | 769,696,205 | 31 |
| 4 | 5 | 169,782,743 | 234 |
| 5 | 6 | 27,057,793 | 1,822 |
| 6 | 7 | 3,300,082 | 3,611 |
| 7 | 8 | 319,624 | 17,329 |
| 8 | 9 | 25,497 | 1,511,067 |
| 9 | 10 | 1,743 | 524,827 |
| 10 | 11 | 100 | 180,469,424 |
| 11 | 12 | 12 | 472,532,614 |

Events `Σ g(n)·count = 11,725,636,648`; FNV-1a64 and SHA-256 of
`(h(1),…,h(10^10))` match the published values exactly.  The 12 locations with
`g=11` (`h=12`) are in the records file and match the `i7tzsg` list.

### New exhaustive extension `10^12 ≤ n < 1.01×10^12`

`results/extension_1e12_plus_1e10_hist.tsv` and
`results/extension_1e12_plus_1e10_records_ge10.tsv`.

| g (open) | h (live) | count | first n |
|---:|---:|---:|---:|
| 0 | 1 | 2,759,919,358 | 1,000,000,000,003 |
| 1 | 2 | 3,955,811,584 | 1,000,000,000,002 |
| 2 | 3 | 2,312,784,420 | 1,000,000,000,001 |
| 3 | 4 | 770,592,758 | 1,000,000,000,000 |
| 4 | 5 | 170,100,080 | 1,000,000,000,044 |
| 5 | 6 | 27,134,898 | 1,000,000,000,078 |
| 6 | 7 | 3,308,096 | 1,000,000,004,474 |
| 7 | 8 | 321,399 | 1,000,000,016,446 |
| 8 | 9 | 25,603 | 1,000,000,082,292 |
| 9 | 10 | 1,698 | 1,000,008,241,249 |
| 10 | 11 | 102 | 1,000,157,205,876 |
| 11 | 12 | 3 | 1,001,611,387,900 |
| 12 | 13 | 1 | 1,008,748,359,127 |

Total events `Σ g(n)·count = 11,731,553,048`; exceptions falling back to exact integer square root: 70,024,350; elapsed 266.90 s; peak RSS 201,508 KB. The four extension locations with `g ≥ 11` are `1001611387900` (g=11), `1005503257715` (g=11), `1006811656232` (g=11), and `1008748359127` (g=12).

## Independent verification

`independent/verify.py` (pure Python stdlib; log `logs/verify.log`) is a
different implementation/check harness.  It checks:

1. prime-factor DFS enumeration of all powerful numbers up to `(200000+1)²-1`
   matches `code/h942` on `N=200000` (histogram, first occurrences, events);
2. all 13 published factorizations at `n=269,215,142,454` (deterministic
   Miller-Rabin, prime bases, all exponents ≥ 2, exact product, strict interval),
   plus exact agreement with the integer-only single-`n` scan;
3. full `10^10` and extension run arithmetic invariants, OEIS A119242 first
   occurrences, 12-record list, and published FNV/SHA digests;
4. integer-only C++ checker `code/window_exact.cpp` (no floating-point event
   assignment; exact 128-bit isqrt on every event) matches the main enumerator
   on four 2,000,000-wide windows near `10^12` (start, middle, near the new
   g=12 location, end of the extension);
5. negative control that interval endpoints `n²` and `(n+1)²` are excluded by
   the strict open-interval test.

## Not checked / limitations

- The full distribution on `[1,10^12)` was **not** recomputed here; the
  minimality of `a(13)=269,215,142,454`, the count 16 of `g=12` below `10^12`,
  and the claim that no `n<10^12` has `g>13` rest on the published/verified
  `zktpyu` computation (reviewed with an independent rerun).  This package
  independently verifies the record window at `a(13)`, the full range to `10^10`,
  and the extension `[10^12,1.01×10^12)`.
- We did **not** search to `10^13` and did **not** find a 14th strict-interval
  powerful number (`g=14`) or prove its absence.  The exhaustive extension is
  the 10¹⁰-wide interval above.
- Extension rows are counted by one C++ implementation; independent checking
  covers arithmetic totals, the three sample windows, integer-only scans, and
  small-range pure-Python enumeration, not a second full extension run.
- No asymptotic result, no Lean formalization, no human refereeing.

## Files

- `code/h942.cpp` — main enumerator (blocks + hyperbola split, exact fallback)
- `code/window_exact.cpp` — independent integer-only range/single-`n` checker
- `code/check_sources.py` — live source/frontier fetch audit
- `code/make_results.py` — parses raw logs into `results/` tables/JSON
- `code/run_all.sh` — reproduction script
- `independent/verify.py` — independent verification script
- `logs/` — source checks, full/extension/small runs with timing, single-`n`
  scans, verification log, environment
- `results/` — histograms, records, published witnesses, summary
- `manifest.sha256` — SHA-256 of all files except itself

## Reproduce

```bash
cd /home/alexis/Documentos/git/General/erdos/942
g++ -O3 -march=native -funroll-loops -o code/h942 code/h942.cpp -lm
g++ -O3 -march=native -funroll-loops -o code/window_exact code/window_exact.cpp -lm
nice -n 10 ./code/h942 1 10000000001 100000000 10 --fnv --sha
nice -n 10 ./code/h942 1000000000000 1010000000000 100000000 10
nice -n 10 ./code/window_exact --single 269215142454
nice -n 10 python3 independent/verify.py
```
