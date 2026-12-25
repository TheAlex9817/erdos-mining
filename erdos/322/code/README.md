# Code provenance

- `census4.c`: new single-threaded exact census program written for this
  package. It enumerates every unordered quadruple
  1 <= a <= b <= c <= d with a^4+b^4+c^4+d^4 <= N, packs
  `(sum << 6) | permutation_weight`, sorts 12,000,000-entry chunks with a
  3-pass 16-bit LSD radix sort, writes 96 MB chunk files, and k-way merges
  them to obtain exact unordered and ordered representation counts for
  every n <= N. It emits checkpoints at 5e8, 1e9 and 1e10, all record
  events, first exact occurrences, histograms, and all n with u(n) >= 8.
  Integer arithmetic only; no floating point, no solver, no threads.

- `merge_census.c`: memory-bounded fast counting stage used for the 10^11
  run. It redistributes the sorted 96 MB chunk files by top key bits into
  187 bucket files (about 15 million entries each, ~120 MB), radix-sorts
  each bucket in memory, and aggregates equal sums while emitting the same
  records/candidates/checkpoints as `census4.c`. Peak RSS was 244 MB.
  Rationale: the direct 236-way heap merge in `census4.c` was running far
  too slowly on the loaded shared host (about 10 minutes to reach n ~
  1.2e10 after generation); its partial output is kept in
  `logs/attempt_1e11_heap_merge_partial.log`. It was terminated after all
  236 (verified) sorted chunks had been written, and `merge_census.c`
  consumed those chunks. The full `census4.c` heap-merge path was
  validated end-to-end at 10^9 and 10^10 against the published frontier.
  `census4.c` accepts an optional `genonly` fifth argument to reproduce
  the generation-only stage.

- `dense_check.c`: independent verification census for a smaller bound
  (used at M = 5e8). It precomputes all unordered pairs and iterates
  canonical pair splits (a,b)|(c,d) with b <= c, incrementing a dense
  byte array `cnt[n]` directly. No sorting, no chunk files. Uses at most
  about 500 MB (one byte per n); the maximum unordered count below 5e8
  is 9, so byte storage is exact (the program aborts on 255).

- Cosmetic note: the earlier `census4.c` validation runs (logs
  `validation_1e9.log`, `validation_1e10.log`) printed consecutive final
  `HIST` summary pairs on one line (missing a newline after each pair). A
  newline was added to the source afterwards; no data or logic changed.
  The final 10^11 result was produced by `merge_census.c`, which prints
  clean separate HIST lines. `verify.py` accepts both forms, and the clean
  histogram is stored in `results/census_1e11_histogram.txt`.

- No external code was copied into this package. The prior 10^10 package
  by David Balsa is only used as an overlap target (its public
  `candidates_u_ge_8.txt` is reproduced in `results/` for comparison with
  attribution and its sha256 recorded in `verify.py`).
