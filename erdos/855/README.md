# Erdős problem #855 / OEIS A023193 — certified admissible-tuple witnesses and frontier table to n=10000

**Status: PARTIAL finite computation.** No resolution of Erdős #855 (the
second Hardy–Littlewood / Segal conjecture) is claimed. The package extends
the **certified lower-bound** table for A023193 from n=2330 to n=10000 with
verified admissible-tuple witnesses, and records one additional **exact**
term beyond the OEIS b-file, `a(2331)=342`, using the published exhaustive
search range (Engelsma, widths ≤2331). Optimality for n ≥ 2332 is **not**
certified here or in the cited databases.

## Definition and exact frontier

OEIS A023193: `a(n)` is the largest `k` such that there is an admissible
`k`-tuple `0=b_1<...<b_k≤n-1`. A `k`-tuple is admissible if for every prime
`p` some residue class mod `p` is absent; only primes `p≤k` need testing,
and `p=2` forces all tuple members even. Equivalently, with
`I_n={0,1,...,floor((n-1)/2)}` (the even positions halved), `a(n)` is the
largest `k` for which some residue `s_p∈{1,...,p-1}` can be omitted mod
each odd prime `p≤k` while at least `k` positions of `I_n` remain.

Live sources checked on 2026-12-25 (UTC; see `logs/frontier_check.txt`):

- `https://oeis.org/A023193` and
  `https://oeis.org/A023193/b023193.txt`: b-file has 2330 terms,
  last line `2330 342`, so the published exact table ends at n=2330 with
  a(2330)=342. `https://oeis.org/A008407` b-file has 342 terms and ends
  `342 2328`; A008407 explicitly notes that values past a(342)=2328 are
  only "best known", not confirmed minimal.
- `https://www.erdosproblems.com/855`: statement, history (Hensley–Richards
  conditional disproof under prime k-tuples), no unconditional solution.
- `https://erdosproblemaday.com/problem/855`: OPEN; its 2026-07-27 working
  report is PARTIAL (447-in-3159 admissible/CRT certificate and fixed-width
  scan through x=10^8), not a solution.
- `https://mathmining.xyz` embedded `const RAW`: 1712 rows and **zero**
  rows with problem field 855; therefore #855 has no MathMining submission,
  no NOORIG entry and no "our ruby" entry.
- Archived Engelsma page
  `https://web.archive.org/web/20240211201124/http://www.opertech.com/primes/k-tuples.html`:
  exhaustive search identified all minimum-width k-tuple variations for
  k=1..342 (widths 3..2331); for k≥343 only "patterns known to exist".
  Consequently `a(2331)=342` is exact under that published exhaustive
  search; it is not in the OEIS b-file. This exactness is external and was
  not recomputed here.
- `https://math.mit.edu/~primegaps/` (Sutherland narrow admissible tuples)
  and its `tuples/` directory: database of admissible tuples k=2..5000.
  Rows are labelled optimal only for k≤342; k≥343 are uncertified
  best-known tuples. We fetched the minimal-diameter files for k=342..1246
  (905 files, 2026-12-25) and verified each tuple locally.

## Result of this package

1. **Exact term beyond the b-file (external exhaustive frontier):**
   `a(2331)=342`. The b-file stops at `a(2330)=342`; Engelsma's exhaustive
   search through width 2331 found maximum k=342, giving the next exact
   term. No new exhaustive search was run for width 2332+.
2. **Certified lower bounds for all n=2331..10000:**
   `results/a023193_2331_10000.tsv` has 7670 rows with columns
   `n, value, status, witness_k, witness_diameter, witness_width`.
   Only n=2331 is labelled `exact`; every n≥2332 is labelled `lower_bound`.
   The bound is supplied by verified witness tuples in
   `results/witnesses.tsv`: 905 tuples for every k=342..1246, each starting
   at 0, strictly increasing, all even, with exact diameter and full
   admissibility check over every prime p≤k.
   Milestones: `L(2331)=342`, `L(2340)=342`, `L(2341)=343`,
   `L(5000)=672` (see table; example rows below), `L(10000)=1246`.
   For n=10000 this gives `a(10000) ≥ 1246` (compare π(10000)=1229; the
   lower bound is not claimed exact). The lower-bound curve equals the
   cumulative best-known Sutherland/Engelsma frontier for n≤10000; 104 of
   the 904 diameters for k=343..1246 are strictly smaller than in
   Engelsma's 2009 summary, and the rest equal it.

Example rows from `results/a023193_2331_10000.tsv`:

| n | lower bound / exact | status |
|---:|---:|---|
| 2331 | 342 | exact (published exhaustive width ≤2331) |
| 2341 | 343 | lower bound |
| 5000 | 672 | lower bound |
| 10000 | 1246 | lower bound |

## Verification

`code/verify.py` is stdlib-only and uses no network. It checks:

- A023193 b-file (2330 terms) is contiguous, monotone with increments 0/1,
  ends at 342, and equals `max{k: A008407(k)≤n-1}` for all n=1..2330 using
  the 342-term A008407 b-file.
- All 905 witness tuples: length k, starts 0, strictly increasing, all even,
  exact diameter/width, and admissibility for every prime p≤k (124,792
  prime-tuple constraints checked; missing residue class exists for each).
- Witness widths are strictly increasing and ≤ Engelsma's 2009 widths for
  all k=343..1246.
- The 7670-row table matches the lower bounds implied by the witnesses,
  marks only n=2331 exact, and has the documented milestone values.
- The independent simulated-annealing search output
  `results/independent_search_343_tuple.txt` has k=343, diameter 2394 and
  is admissible, independently certifying a(2395)≥343 (not used to improve
  the frontier table).
- Negative controls reject the inadmissible tuple `[0,2,4]` (mod 3 covers
  all classes), an odd-perturbed witness, a corrupted A023193 term, and a
  wrong table lower bound.

Observed log: `logs/verify.log`, ending `ALL CHECKS PASSED`
(≈10.5 s, single-threaded, nice -n 10, <100 MB memory).

## Independent search

`code/sa_search.c` is a single-threaded simulated-annealing residue-choice
search (maximise surviving positions in the halved interval). Ten attempts
at the best-known width 2341 for k=343 failed to hit 343 survivors
(`logs/search_sa_343_exact_attempts.log`); a wider run at M=1200 found a
343-element admissible tuple with diameter 2394
(`results/independent_search_343_tuple.txt`, logged in
`logs/search_sa_wide.log`). The frontier witnesses themselves are the
publicly available Engelsma/Sutherland tuples, independently re-verified
here; no new minimal diameter or new exact a(n) beyond n=2331 is claimed.

## Limits (honest optimality status)

- For n ≥ 2332, `a(n)` is only lower-bounded by this package. The
  Sutherland/Engelsma tuples are not certified minimal for k≥343; proving
  optimality would require an exhaustive search of the required widths,
  which was not feasible within the time budget.
- The exactness of a(2331)=342 relies on Engelsma's published exhaustive
  search through width 2331; it was not independently re-run here.
- The problem #855 itself (second Hardy–Littlewood conjecture) remains
  open; this finite table does not decide it. No new account/frontier entry
  on MathMining exists for #855 (checked 2026-12-25).
- No files exceed 100 MB; scratch work was restricted to
  `/tmp/opencode/855`.

## Files

- `body.txt` — claim / checked / not checked / context, ending `claim=partial`.
- `README.md` — this document.
- `code/verify.py` — independent verifier (stdlib only, offline).
- `code/build_results.py` — builds witnesses/tables from local tuple files.
- `code/sa_search.c` — independent single-thread SA witness search.
- `code/fetch_witnesses.py` — archived fetch script for the Sutherland files.
- `results/witnesses.tsv` — 905 verified tuples k=342..1246 (3.5 MB).
- `results/a023193_2331_10000.tsv` — 7670-row lower-bound/exact table.
- `results/oeis_A023193_b.txt`, `results/oeis_A008407_b.txt` — OEIS snapshots.
- `results/engelsma_summary_widths_343_1246.tsv` — 2009 comparison widths.
- `results/independent_search_343_tuple.txt` — SA-discovered k=343 witness.
- `logs/frontier_check.txt` — dated live-source check transcripts.
- `logs/verify.log`, `logs/commands.txt`, `logs/download_witnesses.log`,
  `logs/search_sa_343_exact_attempts.log`, `logs/search_sa_wide.log`.
- `manifest.sha256` — checksums of every file except itself.

Reproduce locally:

```sh
cd erdos/855
nice -n 10 python3 code/verify.py
sha256sum -c manifest.sha256
```
