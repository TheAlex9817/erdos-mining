# Erdős #322 — exact k=4 fourth-power census to 10^11

**Status: PARTIAL finite computation. This does not solve Erdős Problem #322.**

For fixed k ≥ 3, r_k(n) counts ordered representations of n as a sum of k
positive kth powers (equivalently, unordered partitions weighted by
permutations). Erdős #322 asks for the order of growth of r_k(n) and
whether r_k(n) > n^c infinitely often for some c > 0. This package extends
the exact finite census for **k = 4** (sums of four positive fourth powers)
from the previously verified frontier n ≤ 10^10 to **n ≤ 10^11**.

```
N = 10^11, amax = 562
unordered quadruples with sum <= N : 2,830,709,150
distinct n represented             : 2,445,622,285
ordered representations total      : 67,210,007,619

max unordered count = 18 (unique at n = 75,916,436,274; all 18 distinct bases;
                            ordered = 432)
max ordered count   = 432 (same n = 75,916,436,274)
```

Histogram of unordered counts over n ≤ 10^11:

```
1: 2,117,254,333   2: 281,445,569   3: 39,110,436   4: 6,333,968
5: 1,119,672       6: 260,750       7: 62,884       8: 23,778
9: 7,401           10: 2,433        11: 682         12: 225
13: 103            14: 30          15: 12           16: 7
17: 1              18: 1
```

First occurrence of exactly m unordered representations (all m=1..18 occur):

```
m=1 4            m=2 259          m=3 16578        m=4 236674
m=5 2147874      m=6 3847554      m=7 6576339      m=8 13155858
m=9 328118259    m=10 592417938   m=11 677125218
m=13 803898018   m=12 1701067683  m=15 5645172978
m=16 11726851059 m=14 12135621603 m=18 75916436274
m=17 86353064658
```

New records beyond the verified 10^10 frontier:

- `n = 11,726,851,059`: unordered 16, ordered 384 (first 16; all 16 distinct).
- `n = 75,916,436,274`: unordered 18, ordered 432 (first 18; all 18 distinct).
- First 14: `n = 12,135,621,603` (ordered 336, all 14 distinct).
- First 17: `n = 86,353,064,658` (ordered 408, all 17 distinct; occurs after
  the first 18, analogous to the prior 12-after-13 inversion).
- 34,673 values n ≤ 10^11 have unordered count ≥ 8
  (`results/census_1e11_candidates_u_ge_8.txt`).

The older frontier n ≤ 10^10 is reproduced exactly at the 10^10 checkpoint:
histogram, distinct count 245,812,188, entries 284,502,727, all 2,587
candidate rows line-by-line, all first occurrences, and all 35 prior record
events.

## Package layout

- `code/census4.c` — independent exact census implementation (enumeration +
  3-pass LSD radix sort into 96 MB chunks).
- `code/merge_census.c` — memory-bounded bucket redistribution + per-bucket
  radix sort merge used for the 10^11 run (peak 244 MB).
- `code/dense_check.c` — independent dense-array census used to verify
  n ≤ 5·10^8 (500 MB, different algorithm, no sorting).
- `results/census_1e11_records.txt` — record events, first occurrences,
  checkpoints and final summary/histogram.
- `results/census_1e11_histogram.txt` — clean final histogram.
- `results/census_1e11_candidates_u_ge_8.txt` — all 34,673 rows with u ≥ 8.
- `results/census_1e11_candidates_1e10.txt` — restricted to n ≤ 10^10
  (identical to the prior published candidate file).
- `results/census_1e11_hist_5e8.txt`, `_1e9.txt`, `_1e10.txt` — checkpoint
  histograms.
- `results/dense_5e8_hist.txt` — independent dense-check histogram.
- `results/prior_candidates_u_ge_8_1e10.txt` and `results/prior_census_1e10.log`
  — prior published data used only for overlap comparison (sha256 recorded in
  `verify.py`).
- `results/frontier_2026-12-25.txt` — frontier snapshot (mathmining RAW/NOORIG,
  erdosproblemaday problem/submission pages, erdosproblems.com, OEIS).
- `logs/` — actual command logs, `/usr/bin/time -v` resource summaries and
  verification output.
- `verify.py` — standard-library independent verifier.
- `body.txt` — submission text ending `claim=partial`.
- `manifest.sha256` — checksums of all package files.

## Verification

Run:

```sh
nice -n 10 python3 verify.py
```

Recorded run: `logs/verify_output.txt` ends `VERIFY: OK` (2.0 s, 74 MB).
It checks, independently:

1. Total quadruple counts at 5e8, 1e10 and 1e11 by an independent
   pair-splitting + Fenwick counting algorithm (pure Python;
   `2,830,709,150` at 10^11).
2. All histogram / entries / ordered / distinct identities.
3. The 5e8 checkpoint against the separate dense-array program
   (`results/dense_5e8_hist.txt`, exact histogram and counts).
4. Exact reproduction of the prior verified 10^10 frontier: histogram,
   distinct/entries, 2,587 candidate rows, first occurrences, and all 35
   record events.
5. Direct representation enumeration (independent pair-sum lookup) for 48
   distinct n: every record and first occurrence, maxima, anchors
   803,898,018 / 5,645,172,978 / 9,237,977,154 (including distinct-base
   counts matching OEIS A374696), and deterministic samples of the new
   candidate rows.
6. The frontier snapshot facts (including no NOORIG entry and no local
   ruby for problem 322).

## Resource use and limits

All computations ran single-threaded with `nice -n 10`; no solver or
floating point was used. Observed peak RSS: dense check 490 MB (<1 GB),
10^11 merge 244 MB, validation 10^10 run 190 MB, verification 74 MB.
Chunk files were 96,000,000 bytes each (<100 MB); all scratch chunks were
removed after the merge. No package file exceeds 100 MB.

## Reproduction (outline)

```sh
# build
gcc -O3 -std=c11 -o /tmp/census4 code/census4.c
gcc -O3 -std=c11 -o /tmp/merge_census code/merge_census.c
gcc -O3 -std=c11 -o /tmp/dense_check code/dense_check.c

# generation-only (236 sorted chunks, ~22.6 GB scratch) then fast merge
nice -n 10 /tmp/census4 100000000000 SCRATCH OUT_PREFIX genonly
nice -n 10 /tmp/merge_census SCRATCH 236 100000000000 OUT_PREFIX

# independent dense check at 5e8 (500 MB RAM) and verifier
nice -n 10 /tmp/dense_check 500000000 results/dense_5e8 > logs/dense_5e8.log
nice -n 10 python3 verify.py
```

See `logs/commands.txt` for the exact commands, timings and the note on the
aborted slow heap-merge attempt (its chunks were fully generated first and
then consumed by `merge_census.c`).

No asymptotic statement, no proof of any growth-order claim, and no
resolution of Erdős #322 is claimed. `claim=partial`.
