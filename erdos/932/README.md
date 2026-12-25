# Erdős #932 — certified census extension beyond 10^12 and independent checks

## The problem

Let `p_k` be the `k`-th prime. Erdős problem #932 asks whether for infinitely
many `r` there are at least two integers `p_r < n < p_{r+1}` all of whose prime
factors are `< p_{r+1} - p_r`.  Erdős thought this true but with very few such
`r`; he could show that the density of `r` for which at least one such `n`
exists is `0`.

A prime `p = p_r` is called **good** below when, with `q = p_{r+1}` the next
prime and `g = q - p`, at least two integers `n` with `p < n < q` satisfy
`P(n) < g`, where `P(n)` is the largest prime factor of `n`.  The good primes
are OEIS A387863; their prime indices `r` are A387864.

Sources checked live on 2026-12-25 (saved under `logs/live_sources/`, parsed by
`code/check_sources.py`, results in `results/live_sources.json` and
`logs/source_checks.txt`):

- **erdosproblems.com/932** (last edited 20 Dec 2026): exact statement above;
  formalised statement yes; links OEIS A387864, A387863; comments (9), proof
  claims (0).  "Erdős thought this was true but that there are very few such
  `r`. He could show that the density of `r` such that at least one such `n`
  exist is `0`."
- **Formal Conjectures `ErdosProblems/932.lean`** (`logs/live_sources/formal_932.lean`):
  `erdos_932` states infinitude of `r` with at least two `n` in
  `(p_r, p_{r+1})` having `maxPrimeFac n < p_{r+1} - p_r`; the variant
  `erdos_932.variants.one_le` states the density-0 result for at least one.
- **erdosproblemaday.com/problem/932**: "Erdős Problem #932: Smooth numbers in
  prime gaps", status OPEN (community database updated 2025-08-31); no proof or
  disproof known.  Two PARTIAL submissions are listed: `3xqnac` (Antoine
  Menauges, 2026-11-30) and `5c96ef` (backlands420, 2026-12-24).  The site's
  own working report `/report/932` (July 2026) is SKIPPED because the problem
  page already showed other work.
- **OEIS**: A387863 ("Primes p for which there are at least two integers
  p < n < q, all of whose prime factors are less than q - p, where q is the
  next prime following p") and A387864 ("Numbers r ..."); both b-files have
  10,000 terms, ending A387863(10000) = 111,551,057 and A387864(10000) =
  6,386,830.  The first 10,000 good primes from our census are exactly the
  A387863 b-file values.
- **mathmining.xyz RAW/NOORIG** (fetched 2026-12-25): 1712 RAW rows, 160
  NOORIG entries.  For problem 932 there are exactly two RAW rows:
  `3xqnac|932|2026-11-30|Antoine MENAUGES|PARTIAL|PARTIAL` and
  `5c96ef|932|2026-12-24|backlands420|PARTIAL|PARTIAL`.  Problem 932 is not a
  NOORIG key and no NOORIG value mentions it.  There are 91 `thealex9817` rows
  globally and **none** for 932, so the first-ruby condition holds (no existing
  our ruby).

## Published frontier

- `3xqnac` (A. Menauges, 30 Nov 2026) reported counts to 10^11
  (9,587 / 22,369 / 47,404 / 91,959 below 10^8..10^11) with code unavailable;
  verdict PARTIAL.
- `5c96ef` (backlands420, 24 Dec 2026; repository commit
  `52abe141646891ddc491206db0915152a165ef72`) claims **166,597 good primes
  below 10^12** and publishes the full list and C code.  The 25 Dec 2026 review
  verdict is PARTIAL: every listed term was checked, the list is complete
  below 10^10 and in four windows of length 10^9 starting at 5·10^10,
  2·10^11, 5·10^11 and 9.99·10^11 (counts 435, 144, 55, 69), but completeness
  above 10^10 outside those windows rests on the submitter's run.  Reported
  checkpoints: 10^8: 9,587; 10^9: 22,369; 10^10: 47,404; 10^11: 91,959;
  2·10^11: 110,778; 5·10^11: 140,423; 10^12: 166,597.  Largest good prime
  below 10^12: 999,954,656,971 (gap 112).  Record 10 qualifying `n` at
  p = 31,397.

## What this package provides

All computations are single-threaded, launched with `nice -n 10`, and peak RSS
is under 4 MB; all files are far below 100 MB.  The primary program is
`code/census.c` (segmented sieve; scaled log-sums of the 1024-smooth part and
largest prime factor below 1024 for every integer; every candidate qualifier
is confirmed by exact division; the program aborts if any gap reaches 1024).
The observed maximal gaps in the computed ranges are below 500, so the smoothness
bound 1024 is safely above every gap encountered.

1. **Complete exhaustive census in `[0, 2·10^10)`** —
   58,312 good primes; primes in range 882,206,716.  Checkpoints match the
   published values exactly: 10^8: 9,587; 10^9: 22,369; 10^10: 47,404;
   2·10^10: 58,312.  The first two 10^10 blocks have 47,404 and 10,908 terms,
   matching the prior block files.  Maximum qualifying count is 10 at
   p = 31,397; maximum gap met is 382 at p = 10,726,904,659.  This independently
   certifies completeness through 2·10^10 (extending the previously reviewed
   complete range 10^10 by one full 10^10 block) and matches the prior list
   term for term on `[0,2·10^10)`.

2. **New complete block `[10^12, 1.01·10^12)`** —
   **386 new good primes beyond 10^12**; primes in block 36,184,208.
   First term: 1,000,000,888,771 (gap 178, 2 qualifying `n`);
   last term: 1,009,998,079,999 (gap 174, 2 qualifying `n`).
   Maximum qualifying count in the block: 3 at p = 1,001,522,264,411;
   maximum gap met: 462 at p = 1,001,473,527,781.
   Per-10^9 checkpoints inside the block: 35, 76, 118, 148, 192, 231, 270, 303,
   348, 386.  This extends the frontier beyond 10^12 by a complete 10^10 block
   and proves the largest certified good prime is at least 1,009,998,079,999
   (previous published maximum below 10^12 was 999,954,656,971).  Combined with
   the prior claim below 10^12, the count below 1.01·10^12 is 166,597 + 386 =
   166,983 (the part `(2·10^10,10^12) \ (four windows)` still relies on the
   prior submitter's run; see Not checked).

3. **Independent recreation of the four prior 10^9 windows** —
   exact counts 435, 144, 55, 69 at `[5·10^10,5.1·10^10)`,
   `[2·10^11,2.01·10^11)`, `[5·10^11,5.01·10^11)`,
   `[9.99·10^11,10^12)`, and their term lists equal the published list slices
   exactly.

4. **Independent verification** —
   - `independent/verify.c` uses deterministic Miller-Rabin (bases 2,3,5,7,11,
     13,17, valid below 341,550,071,728,321) and direct trial division by every
     integer `2..g-1`, with no segmented sieve.  It rechecks every term from
     the definition (p and p+g prime, no prime strictly between, exact count of
     qualifying `n` equals k): **59,401/59,401 terms produced here, 0 bad**
     (`logs/verify_terms.log`), and **all 166,597 published prior terms, 0 bad**
     (`logs/verify_prior_terms.log`).
   - Independent enumeration by the same verifier: full `[0,3,000,000)` gives
     2,064 terms (216,816 primes), equal to our census; four 10^7 windows at
     `[10^10,1.001·10^10)`, `[1.999·10^10,2·10^10)`,
     `[10^12,1.00001·10^12)` and `[1.00999·10^12,1.01·10^12)` give exactly
     9/434,650, 7/421,432, 1/361,726 and 1/362,162 terms/primes, matching the
     census term lists and prime counts exactly
     (`logs/window_census_check.txt`).
   - `independent/verify_results.py` checks 71 structural/cross-source
     assertions (sorting, ranges, prior-list slice equality, checkpoints,
     OEIS b-file consistency, live-source flags, verifier logs):
     **71 passed, 0 failed** (`logs/verify_results.log` ends
     `ALL CHECKS PASSED`; summary in `results/verification_summary.json`).

## Files

- `body.txt` — MathMining body with required sections and `claim=partial`.
- `code/census.c` — primary single-thread segmented sieve (compiled binary
  `code/census` also present); `code/check_sources.py`; `code/make_summary.py`.
- `independent/verify.c` + compiled `independent/verify`;
  `independent/verify_results.py`.
- `results/prefix_terms_2e10.txt` (58,312 lines `p g k`),
  `results/new_block_1010e9_terms.txt` (386 lines),
  `results/win_*_terms.txt` (four windows),
  `results/indep_enum_*.txt` (independent enumerations),
  `results/summary.json`, `results/verification_summary.json`,
  `results/live_sources.json`, checkpoint TSV files,
  `results/reference_prior/` (downloaded prior list/code/blocks/commit),
  `results/size_check.txt`.
- `logs/` — `commands.txt`, `environment.txt`, `source_checks.txt`, run
  stdout/timing logs, independent verification logs, and `logs/live_sources/`
  raw fetched pages/b-files used for the frontier check.
- `manifest.sha256` — checksum of every package file except itself.

## Not checked / limitations

- **Infinitude is not addressed.**  No proof, disproof, asymptotic density
  result, or Lean formalization is claimed.  This is finite computation only.
- **Completeness of the entire interval `[2·10^10,10^12)` is not recomputed.**
  Within it we only independently recreated the four published 10^9 windows;
  outside those windows the count and completeness of the 166,597 terms below
  10^12 still rest on the prior submitter's run.  We did verify every one of the
  166,597 listed terms individually from the definition (0 failures).
- **No search beyond 1.01·10^12** was performed.  The new block is certified
  complete only up to 1,010,000,000,000; the largest certified good prime is
  1,009,998,079,999.  Whether good primes continue beyond is not settled here.
- The new block's total prime count 36,184,208 is exact within our sieve and
  cross-checked on sampled 10^7 subwindows, but was not compared against an
  external π(1.01·10^12) table; π(10^8), π(10^9), π(10^10), π(2·10^10) do match
  published values, and π(10^12)=37,607,912,018 is quoted from the prior source.
- No MathMining submission, OEIS edit, commit, push, or other repository
  modification was made.  No human referee was involved.
