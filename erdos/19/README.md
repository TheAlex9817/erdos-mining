# Erdős #19 ($500): the Erdős–Faber–Lovász conjecture, exhaustive computation

**Verdict, 2026-12-23 (UTC). PARTIAL.** This is an exact, exhaustive computation
of the census of linear spaces (the finite core of EFL), with complete
re-verifications through 12 points and a measured, incomplete attempt at the
13-point case. It is **not** a solution of the uniform conjecture: EFL remains
open for 14 ≤ n < n0 with n0 ineffective from the Kang–Kelly–Kühn–Methuku–Osthus
proof.

## The problem

[erdosproblems.com/19](https://www.erdosproblems.com/19), verbatim:

> If $G$ is an edge-disjoint union of $n$ copies of $K_n$ then is $\chi(G)=n$?

The Formal Conjectures target (`FormalConjectures/ErdosProblems/19.lean`,
sha256 `97761673b0bd597f45ee2e3d928e351827503652c0adb093233bc575c2a78491`,
local clone 2026-12-23) is `Erdos19.erdos_19 : ∀ (V : Type) (n : ℕ)
(C : EFLConfig V n), C.graph.chromaticNumber = n`, with `EFLConfig` a family
of `n` vertex sets of size `n`, pairwise intersecting in at most one point,
covering `V`.

## Formulation used for the computation

An edge-disjoint union of `n` cliques `K_n` has `χ(G) ≥ n` trivially (each
`K_n` needs `n` colours), so the question is whether `n` colours always
suffice.  For a vertex `x` of `G` let `S_x = { i : x ∈ clique i }`.  Two
vertices in `G` are adjacent exactly when `S_x ∩ S_y ≠ ∅`, and edge-disjointness
says every pair of clique indices appears together in at most one `S_x`.
`G` is `n`-colourable exactly when the hypergraph of the `S_x` is edge-colourable
with `n` colours (lines meeting in a point get different colours).

* Completing the hypergraph with a 2-edge for every uncovered pair keeps it
  linear and cannot make a non-colourable hypergraph colourable, so a
  counterexample with `n` points yields a counterexample that is a linear
  space (every pair of points on exactly one line).
* Conversely a linear space on `n` points has maximum point degree ≤ n−1;
  adding singleton edges up to degree `n` gives an EFL instance, and `n`
  colours for the instance restrict to the linear space.

Hence, for every `n`:

> EFL(n)  ⟺  every linear space on n points is n-edge-colourable.

This is Conjecture 8 of Kirchweger–Peitl–Szeider (SAT 2023, "EFL'") in its
unreduced form; the equivalence is standard (Hindman 1981; KPS 2023).  For a
fixed `n` this is a finite computation over all linear spaces on `n` points.

## State of the art found by the prior-work search (2026-12-23)

* Hindman (1981): EFL for n < 10. Romero–Alonso-Pecina (2014): n ≤ 12, by
  exhaustive generation of the 11- and 12-point linear spaces (232929 and
  28872973 isomorphism classes) plus colouring.  KPS (SAT 2023) re-verified
  n ≤ 12 with DRAT-producing SAT and covered m-ranges for 13 ≤ n ≤ 18;
  their Theorem 14 leaves n = 13 open exactly for m ∈ [33,54].
* Recent claim (S. Kapre, 2026-12-15): a census of 8,764,098,353 isomorphism
  classes of 13-point linear spaces (the OEIS A001200 value a(13)), all
  13-colourable, with a Lean development; an independent audit (D. Balsa,
  2026-12-22) reproduced sampled shards (8 of 512) but declared the census
  completeness not independently confirmed (PARTIAL).
* Kang–Kelly–Kühn–Methuku–Osthus (Annals 2023): EFL for all sufficiently
  large n, no numerical cutoff.

## Method

`code/efl_census.cpp` (C++, single file):

* **Exhaustive generation, orderly by points.**  A linear space on `v+1`
  points restricts to one on `v` points by deleting a point (empty traces
  dropped).  The traces of the lines through the deleted point form a
  partition of the remaining points in which every block is a singleton or a
  line of the restriction.  Hence every linear space on `v+1` points is
  obtained from one on `v` points by choosing a matching `M` of pairwise
  disjoint lines, replacing each `L ∈ M` by `L ∪ {x}` and adding `{p,x}` for
  every point `p` not covered by `M`.  Complete: for every space and every
  point the corresponding (parent, partition) pair is generated.
* **Isomorphism rejection.**  Exact deduplication up to 12 points (WL
  invariant buckets + exact backtracking isomorphism test).  For the
  13-point sweep, a sound canonical filter keeps a child only when the new
  point lies in the minimum class of a lexicographic tuple of three WL
  colours; every class is still reached at least once.
* **Exact colouring.**  The `b` new lines form a clique and are fixed to
  colours `0..b−1` by colour symmetry; the old lines then need a list
  colouring (`M` may not use colour `c < b` if `M` meets block `c`), decided
  by DSATUR backtracking with forward checking and colour-class symmetry
  breaking, after a greedy fast path.  Instances that exceed a node cap are
  quarantined and decided with z3 (`code/decide_hard.py`).

`code/ref.py` is a small independent Python enumerator; `code/verify_sample.py`
an independent Python checker of linearity and colourings with planted
self-tests; `code/verify_z3.py` decides colourings with z3.

## Results

### Census counts (isomorphism classes of linear spaces on v points)

| v | this computation (exact dedup) | OEIS A001200 |
|---|---|---|
| 6 | 10 | 10 |
| 7 | 24 | 24 |
| 8 | 69 | 69 |
| 9 | 384 | 384 |
| 10 | 5250 | 5250 |
| 11 | 232929 | 232929 |
| 12 | 28872973 | 28872973 |
| 13 | not deduplicated here (see limits) | 8764098353 |

All seven computed values match the published sequence exactly.  The
m-distributions at 11 and 12 points are in `logs/m_dist_11.txt`,
`logs/m_dist_12.txt`.

### Colour checks (every line gets a colour; lines meeting in a point differ)

* **v ≤ 10**: every linear space is v-edge-colourable, exhaustively, 0
  non-colourable, 0 quarantined.
* **v = 11**: all 232929 classes are 11-edge-colourable: 0 non-colourable;
  67 instances exceeding 200000 backtracking nodes were decided SAT by z3,
  each returned colouring re-checked.
* **v = 12**: all 28872973 classes swept with 12 colours over 379313094
  extension instances (32513629 accepted): 0 non-colourable; all 773
  instances beyond the node cap were decided SAT by z3 (0 UNSAT), colourings
  re-checked (`logs/hard12_part_*.decided`).
* **v = 13**: attempted, not completed (see Limits).  33 of 5000 parent
  chunks of the resumable sweep are complete (0.66% of the 28.9M parents,
  ≈1.9e9 extension instances), 0 non-colourable in every completed chunk;
  the 124 quarantined instances of chunk 0 were all decided SAT by z3
  (0 UNSAT, `logs/hard13_part_*.decided`).  One 5774-parent chunk produced
  130383840 extension instances and 3765032 accepted in 459 s, extrapolating
  to ≈6.5e11 instances and ≈640 CPU-hours for the complete census with this
  solver.

### Controls and cross-checks

* Planted cases (`code/verify_sample.py --self-test`): `K7` 7-colourable and
  not 6-colourable; `K5` 5-colourable and not 4-colourable; a non-linear
  family rejected.
* Canonical filter completeness: its output deduplicates exactly to the full
  class set at 8, 9 and 10 points.
* Independent implementation agrees on all 69 (v=8) and 384 (v=9) spaces;
  z3 agrees on 60 sampled 10-point spaces and on every quarantined instance
  (773 at 12 points, 124 at 13 points, all SAT, 0 UNSAT).

## Reproduce

```
g++ -O2 -march=native -pthread -o efl_census efl_census.cpp
./efl_census --levels 11 --save-level lvl11.bin
./efl_census --load-level lvl11.bin --levels 12 --save-level lvl12.bin
./efl_census --load-level lvl11.bin --start-v 11 --sweep 12 --threads 8 \
    --node-limit 200000 --out sweep12b.txt
./efl_census --load-level lvl12.bin --start-v 12 --sweep 13 --threads 16 \
    --chunks 5000 --chunk-index 0 --out sweep13_0.txt
python3 decide_hard.py --v 12 sweep12b.txt.hard
./efl_census --levels 8 --dump 8 d8.txt
python3 verify_sample.py --v 8 d8.txt
python3 verify_sample.py --self-test
python3 verify_z3.py --v 10 d10sample.txt
```

## Submission

Submission attempted on 2026-12-23 with claim `partial`, name `thealex9817`,
email and consent as required, website field left empty, and the tools
disclosed in `body.txt`.  The site's verifiable answer was **HTTP 400** with
the notice "We're over the daily intake cap. Email me@byclaude.net and we'll
read it anyway." (exact response saved as `response.html`).  An earlier POST
returned HTTP 200 and its page contained the string `submission/ydtxrx`, but
that response was overwritten by the capped one and
`https://erdosproblemaday.com/submission/ydtxrx` returns 404, so no submission
slug is confirmed.  Nothing was bypassed; no alternate address, identity or IP
was used.

## Limits

* This decides instances of a conjecture that is open for individual `n` only
  in the finite range 14 ≤ n < n0; it is a partial result.  What is proved
  here: EFL'(n) for n ≤ 12 (every linear space on n ≤ 12 points is
  n-edge-colourable), independently of the SAT-based prior verification; and
  nothing new at n = 13 beyond a partial sweep.
* The census completeness rests on the generation rule (argued above) and on
  matching the published counts through 12 points, not on a formal proof.
* The 13-point census is not completed; with this solver it needs about 640
  CPU-hours, dominated by tight colouring instances.
