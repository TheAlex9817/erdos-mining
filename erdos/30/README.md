# Erdős #30 / OEIS A143824 — exact h(N) for N ≤ 587 and explicit extremal Sidon sets

## Result in one paragraph

Let `h(N)` be the maximum size of a Sidon subset of `{1,...,N}` (equivalently, all
pairwise differences distinct, i.e. a Golomb ruler with marks in `{1,...,N}`). The
live OEIS sequence for `h(N)` is **A143824**, not A003022: A003022 lists the optimal
Golomb-ruler **lengths** `G(k)`, and `h(N) = max{k : G(k) <= N-1}` (with `G(1)=0`).
On 2026-12-25 the live A143824 b-file has terms `n = 0..586` (last term `a(586)=28`;
the comment says exact through 586). We extend the **exact** range by one term:

- **`h(587) = 28`**, proved from the published optimality `G(28)=585` by an elementary
  endpoint-gap lemma (no new large computation needed).

We also provide explicit extremal Sidon subsets of `{1,...,N}` for **every**
`N = 0..587` (`results/extremal_sidon_sets_0_587.txt`), verify all 588 witnesses
directly from the definition, and independently re-prove by our own exhaustive search
that `G(k) = A003022(k)` for **k = 2..13** (`N ≤ 106`) with UNSAT runs and explicit
witnesses. Beyond 587 we verify a 29-mark Golomb ruler of length 623 (Singer `q=29`),
which yields only the lower bound `h(N) ≥ 29` for `N ≥ 624`; no exact value past 587
is claimed.

## Definitions, offset, equivalence

- Problem page: <https://www.erdosproblems.com/30> (last edited 2026-12-20, prize
  `$1000`): “Let `h(N)` be the maximum size of a Sidon set in `{1,...,N}`. Is it true
  that, for every `ε>0`, `h(N)=N^{1/2}+O_ε(N^{ε})`?” Status: open. Current published
  upper bound cited there: `h(N) ≤ N^{1/2}+0.98183N^{1/4}+O(1)` (Carter–Hunter–O'Bryant).
- A Sidon set here means all pairwise differences are distinct (equivalently all
  unordered sums `a+b` with `a ≤ b`, repetition allowed, are distinct). Shifting
  `x ↦ x-1` identifies a size-`k` Sidon subset of `{1,...,N}` with a `k`-mark Golomb
  ruler of length `≤ N-1`.
- A003022 has offset `2,2` and lists `G(k)` for `k=2..28` (last `G(28)=585`).
  A143824 has offset `0,3` and lists `h(N)` for `N=0..586` in the live b-file.
  `h(N)=max{k : G(k) ≤ N-1}` reproduces all 587 stored A143824 terms `N=0..586` with
  **0 mismatches**.

## Live source check (2026-12-25)

Full log: `logs/live_sources_2026-12-25.txt`.

- **mathmining.xyz** (RAW embedded in the page): 1712 RAW rows; **0 rows for problem
  30**; therefore no NOORIG entry for a problem-30 submission; `thealex9817` has 91
  RAW rows in total and **0 rows for problem 30** (no existing ruby by us on #30).
- **erdosproblems.com/30**: open, `$1000`, statement above, links OEIS A143824,
  A227590, A003022; last edited 20 December 2026. Current record upper bound
  `N^{1/2}+0.98183N^{1/4}+O(1)`.
- **erdosproblemaday.com/problem/30**: OPEN, database updated 2025-08-31, no
  submission links/attempts listed on the page.
- **OEIS A003022** (<https://oeis.org/A003022>): “Length of shortest (or optimal)
  Golomb ruler with n marks”, offset 2,2; b-file has n=2..28, last `28 585`; exact
  values only through 28 marks (OGR-29 is open).
- **OEIS A143824** (<https://oeis.org/A143824>): “Size of the largest subset of
  {1,...,n} with all differences distinct”, offset 0,3; b-file has n=0..586, last
  `586 28`; comment (Tyler Satchel Orden, Aug 04 2026) states exact for n ≤ 586 and
  explicitly derives terms from A003022 through 28 marks.
- **OEIS A227590**: `A003022(n)+1` (with a(1)=1), b-file n=1..28; context only.
- **OEIS A106683**: rows of optimal Golomb-ruler marks, rows 1..28 (406 flattened
  entries); used as explicit witnesses for our extremal sets.
- **OGR(29) context** (fetched 2026-12-25): best known upper bound `G(29) ≤ 623`
  (Singer `q=29`; witness in `results/beyond_587_witness_29_623.txt`, also matching
  the Rokicki–Dogon table), simple lower bound `G(29) ≥ 587` (see lemma below);
  `G(29)` is unknown. Sources checked: few-shots.ai/problems/p014,
  beatarxiv.org/problems/golomb-ruler-k29/.

## Methods and proof

### 1. Published exact range N ≤ 586

For `k=2..28`, `G(k)` is the published optimal Golomb-ruler length (A003022);
exactness for `k=24..28` comes from distributed.net's exhaustive OGR searches
(OGR-28 completed 2022, `G(28)=585`). We check that the A106683 rows are valid
Golomb rulers of the stated lengths and derive `h(N)` for `N=0..586` from them;
all 587 values match the live A143824 b-file exactly.

### 2. New exact term h(587)=28 (endpoint-gap lemma)

Let `x_0 < x_1 < ... < x_28` be a 29-mark Golomb ruler of length
`L = x_28 - x_0`, and put `a = x_1 - x_0 > 0`, `b = x_28 - x_27 > 0`.
Deleting `x_0` leaves a 28-mark Golomb ruler of length `L-a`, hence
`L-a ≥ G(28) = 585`. Deleting `x_28` gives `L-b ≥ 585`. If `L ≤ 586`, then
`a ≤ L-585 ≤ 1` and `b ≤ 1`, so `a=b=1`; but `a` and `b` are differences of two
different pairs of marks, and a Golomb ruler has all differences distinct.
Contradiction. Thus `G(29) ≥ 587`, so there is no 29-element Sidon subset of
`{1,...,587}` (which would have span `≤ 586`). An explicit 28-element subset exists
(e.g. the shifted optimal 28-mark ruler), so **`h(587)=28`**.

This proof uses only the published `G(28)=585`; the distinct-pair argument is
elementary and checked again in `verify.py`. Note `G(29) ≥ 587` does **not** determine
`h(588)`: a 29-mark ruler of length 587 is not excluded by this argument.

### 3. Local exhaustive OGR certification k=2..13

`code/exhaustive_ogr.cpp` is a single-threaded depth-first search with difference
bitmask, prefix/suffix pruning using only optimal lengths of smaller orders already
proved in the same run, and reflection symmetry. For each `k=2..13` it runs:

- a complete search at maximum length `G(k)-1`: **UNSAT** (no k-mark ruler of length
  `≤ G(k)-1`), and
- the search at `G(k)`: an explicit witness ruler.

Node counts and times are recorded in `logs/independent_ogr_search.log` and copied to
`results/independent_ogr_exact.txt`. The k=13 UNSAT run used 1,246,687,297 nodes
(313.5 s wall in the recorded run) and the k=13 witness search 251,333,224 nodes
(61.8 s); total run time was 6m34s wall, max RSS 4208 KB, one thread, `nice -n 10`.
For k=14..28 we rely on the published OGR optima (A003022); we did not re-run those
massive searches.

### 4. Extremal witnesses for every N=0..587

`code/make_extremal_sets.py` builds `results/extremal_sidon_sets_0_587.txt` by
shifting the A106683 optimal ruler of order `h(N)` by `+1`. Every row is verified
directly from the definition (differences distinct **and** unordered sums `a+b`
distinct). For `N=587` the same 28-mark optimal ruler fits in `{1,...,587}`, and the
lemma proves size 28 is maximal.

### 5. Beyond 587 (lower bound only)

The 29-mark ruler of length 623 in `results/beyond_587_witness_29_623.txt` is checked
to have 406 distinct differences; shifting by +1 gives a 29-element Sidon subset of
`{1,...,624}`. Hence `h(N) ≥ 29` for `N ≥ 624`. This is a known construction
(Singer `q=29`), not a new record, and it is **not** an exact result for any `N>587`.

## Verification

Run:

```sh
cd erdos/30
python3 verify.py
```

`verify.py` (Python standard library only) checks:
- live reference b-files A143824 (0..586), A003022 (2..28) and A106683 rows 1..28;
- `h(N)` formula reproduces all A143824 terms 0..586 (0 mismatches);
- all 588 stored extremal witnesses N=0..587: membership, size, distinct differences,
  and distinct unordered sums;
- the endpoint-gap lemma and `h(587)=28` beyond the live b-file;
- a fresh independent Python exhaustive search for `k=2..9` (UNSAT at `G(k)-1`,
  witness at `G(k)`);
- the stored C++ exhaustive records for `k=2..13` (witness validity + complete UNSAT
  lines);
- the 29-mark length-623 lower-bound witness.

Log: `logs/verify.log` (ends with `VERIFY: OK`).

## Reproduction

```sh
cd erdos/30
# 1) regenerate extremal witness table from stored reference files
python3 code/make_extremal_sets.py
# 2) compile and run the independent exhaustive OGR search (k=2..13; ~7 min, 1 thread)
g++ -O3 -march=native -o /tmp/opencode/30/exhaustive_ogr code/exhaustive_ogr.cpp
nice -n 10 /tmp/opencode/30/exhaustive_ogr 13 > logs/independent_ogr_search.log 2>&1
# 3) extract concise result lines and verify
grep -E '^(#|UNSAT|WITNESS|SUMMARY)' logs/independent_ogr_search.log > results/independent_ogr_exact.txt
python3 verify.py | tee logs/verify.log
# 4) manifest
find . -type f ! -name manifest.sha256 | LC_ALL=C sort | xargs sha256sum > manifest.sha256
sha256sum -c manifest.sha256
```

## Limitations and non-claims

- The open asymptotic question of Erdős #30 is untouched.
- Exact `h(N)` beyond `N=587` is not claimed. `h(588)` is not settled by our lemma;
  settling further values requires deciding whether 29-mark rulers of lengths `587`,
  `588`, ... exist, i.e. progress on OGR-29 (`587 ≤ G(29) ≤ 623`).
- The values for `N` where `h(N)` depends on `G(k)` for `k=14..28` rest on the
  published OGR optimality proofs (distributed.net/A003022); only `k=2..13` were
  re-proved exhaustively here.
- `h(587)=28` follows rigorously from the published `G(28)=585`; no new computation
  beyond the elementary lemma is needed for that one term.
- The 29-mark length-623 witness is a known Singer construction and only a lower
  bound (`h(N) ≥ 29` for `N ≥ 624`), not an exactness result.
- No formal Lean proof; no priority claim; source checks are dated 2026-12-25 and
  not an exhaustive literature search.

## Package layout

- `README.md`, `body.txt` (submission text ending `claim=partial`).
- `code/exhaustive_ogr.cpp` — local exhaustive OGR certification for k=2..13.
- `code/make_extremal_sets.py` — builds the 588 explicit extremal Sidon witnesses.
- `verify.py` — independent verifier (standard library).
- `results/ref_oeis_A143824_b.txt`, `ref_oeis_A003022_b.txt`,
  `ref_oeis_A106683_marks.txt` — saved OEIS reference data (fetched 2026-12-25).
- `results/extremal_sidon_sets_0_587.txt` — explicit witnesses for every N=0..587.
- `results/independent_ogr_exact.txt` — exact local OGR results (k=2..13).
- `results/beyond_587_witness_29_623.txt` — 29-mark length-623 lower-bound witness.
- `logs/live_sources_2026-12-25.txt`, `logs/independent_ogr_search.log`,
  `logs/verify.log` — commands/outputs and dated source checks.
- `manifest.sha256` — SHA-256 checksums of all package files.

## Tool/environment notes

Single thread, `nice -n 10`, peak RSS well below 1 GB (the exhaustive search uses a
few MB). Scratch directory `/tmp/opencode/30`. No git add/commit/push performed.
