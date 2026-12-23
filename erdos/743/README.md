# Erdős #743 — tree packing conjecture, exhaustive verification for n <= 10

Problem (erdosproblems.com/743): let T_2, ..., T_n be trees with |V(T_k)| = k.
Can K_n always be written as the edge-disjoint union of the T_k?  This is the
tree packing conjecture of Gyárfás.  Since sum_{k=2..n} (k-1) = C(n,2), a
packing is the same as a decomposition of K_n.

**Result (exact computation, PARTIAL): yes for every n <= 10.**  For each
n in 5..10 we solved every combination of *unlabeled* tree shapes (one tree per
size k = 2..n) and found an explicit packing in every case: 45,813,678
instances, 0 UNSAT, 0 timeouts.  Because K_n is vertex-transitive, a packing
exists for one representative of each isomorphism class iff it exists for all
labelled trees, so this is exhaustive.

| n | tree-shape combinations | packed | UNSAT | timeouts | search nodes (sum) | hardest instance (nodes) |
|---|---|---|---|---|---|---|
| 5 | 6 | 6 | 0 | 0 | 84 | 14 |
| 6 | 36 | 36 | 0 | 0 | 732 | 24 |
| 7 | 396 | 396 | 0 | 0 | 10,893 | 34 |
| 8 | 9,108 | 9,108 | 0 | 0 | 332,589 | 117 |
| 9 | 428,076 | 428,076 | 0 | 0 | 20,272,992 | 3,006 |
| 10 | 45,376,056 | 45,376,056 | 0 | 0 | 2,908,356,200 | 188,822 |

The number of unlabeled trees of each size used is OEIS A000055
(1, 1, 2, 3, 6, 11, 23, 47, 106 for k = 2..10), independently checked by
enumerating all labelled trees through Prüfer codes for k <= 10.

## Prior work

- Erdős problem page and its references: Fishburn [Fi83] proved n <= 9;
  Gyárfás–Lehel [GyLe78] for star/path families; Bollobás [Bo83] for the
  smallest trees; asymptotic results by Joos–Kim–Kühn–Osthus [JKKO19],
  Allen–Böttcher–Clemens–Hladký–Piguet–Taraz [ABCHPT21], Janzer–Montgomery
  [JaMo24].
- erdosproblemaday.com/problem/743 reports, in its review of a reader
  submission (2026-12-22), that Uyar's Lean development proves n <= 14 and
  covers 63.34% of the "shape pairs" at n = 15, and that the reader submission
  (Alberto Carmona, 2026-12-21) certifies K_15 for one sequence of orders 2..15.
  Those claims were not checked here.

This directory therefore contains an *independent re-verification* of the
small cases up to n = 10 (with the n = 10 case, 45.4M instances, beyond the
n <= 9 recorded in the erdosproblems.com references), not a new proof of the
conjecture.

## Method

- `code/gen_trees.py`: all unlabeled trees on k vertices (rooted-tree
  multisets, canonicalised at the centre), counts checked against A000055.
- `code/check_trees.cpp`: independent completeness check; enumerates all k^(k-2)
  labelled trees via Prüfer codes and requires every isomorphism class to be
  listed.  PASS for k <= 10 (k = 10 is 10^8 labelled trees).
- `code/solver.cpp`: exact backtracking search.  Trees are placed in
  decreasing size; the spanning tree T_n is fixed to the identity embedding
  (all embeddings are equivalent under S_n); forward-checking on remaining
  degrees, degree-majorisation pruning, and star leaf symmetry breaking.
  Per-sequence search is bounded (4e8 nodes) and a run that hit the bound
  would be reported as `timeout`, never as packed.
- `code/verify_cert.py`: independent Python verifier: re-decodes the sequence
  from the tree files, checks each source shape is a tree, the map is
  injective, the mapped edges are exactly a copy of the shape, pairwise
  edge-disjoint, and cover all C(n,2) edges of K_n.
- `code/naive_pack.py` + `code/xcheck_sample.py`: a second, independently
  written Python solver with no pruning or symmetry reduction, cross-checked
  on sampled sequences.
- `code/solver.cpp` mode `instance` gives controls: two K_{1,3} stars into K_4
  is correctly reported UNSAT (exit 10); P4 + P3 + K2 into K_4 is SAT.

### Commitment scheme

For every instance the solver streams `seq (8 bytes LE) | status (1) | mapping
(one byte per tree vertex)` into two FNV-1a 64-bit accumulators, per block of
65,536 sequences.  `logs/blocks_n<N>.bin` stores the (h1,h2) pair per block in
order; its SHA-256 is the run commitment.  The digest is independent of thread
scheduling (blocks are computed and hashed in index order).  It commits to
every certificate without storing all of them; any certificate can be
regenerated from the sequence index with `solver cert`.

| n | block stream SHA-256 |
|---|---|
| 5 | `58b227737d0d58b4f2820fe6a1dde242303ea8fd613a53b078fd37dfc0075362` |
| 6 | `3df1268c3ff85f8ed8d527b94ed90ace3eed13caf5e585f68a392bb6e979d9b7` |
| 7 | `dc8419a74df602ae3c05defa4702fae757b3a7e990614dc1150c0115d23d2bfb` |
| 8 | `69aa4980bac8d70f89245ab73464c9382b12b4f2eb9c9fa142d31c9a333fc388` |
| 9 | `2d16321e7bf56e3a74550a0feb3f0e0f40ccc7b58b1d11b9c12d47bb849de606` |
| 10 | `164511ce807ff1f8251da39a8ebc25a90f88b2464798983d31b2958f07d0aae6` |

Full file hashes are in `logs/hashes.txt`.

## Verification evidence

- `logs/verify_samples.txt`: certificates for (n,seq) = (8,8316), (9,71934),
  (10,9451955), (10,13241446) independently verified in Python (PASS), plus a
  mutation control that is correctly rejected.
- `logs/xcheck_n8.txt`: 5 sampled n=8 sequences solved by the independent
  naive Python solver, mappings verified, agreement with the C++ solver.
- `logs/controls.txt`: UNSAT / SAT controls.
- `logs/stats_n*.txt`: per-block statistics (counts, node sums, maxima,
  hardest sequence index, seconds) for every run.
- `certs/`: sample certificates in JSON.

## Reproduce

    python3 code/gen_trees.py 10 data
    g++ -O3 -march=native -fopenmp -std=c++17 -o code/solver code/solver.cpp
    g++ -O2 -std=c++17 -o code/check_trees code/check_trees.cpp
    for k in 2 3 4 5 6 7 8 9 10; do ./code/check_trees $k data/trees_$k.txt; done
    for n in 5 6 7 8 9 10; do OMP_NUM_THREADS=8 ./code/solver enumerate --n $n \
        --treedir data --blocks logs/blocks_n$n.bin --stats logs/stats_n$n.txt \
        --certs logs/hard_n$n.jsonl; done
    sha256sum logs/blocks_n10.bin
    ./code/solver cert --n 10 --treedir data --seq 13241446 | \
        python3 code/verify_cert.py --n 10 --seq 13241446

## Limits (what this is not)

- Not a proof of the conjecture, and not new for n <= 14: a Lean development
  by Uyar is reported to cover n <= 14 (not verified here).
- n = 11 and above are not checked here: the n = 11 product is
  10,663,373,160 instances, about 8 CPU-hours at the measured rate, outside
  this session's budget.  No claim is made for n >= 11 beyond the cited
  literature.
- The commitment digest is a hash, not stored certificates for all 45.4M
  instances; individual certificates are reproducible deterministically.
- Unlabeled shapes suffice because K_n is vertex-transitive (a standard
  reduction); only simple undirected trees are considered.
