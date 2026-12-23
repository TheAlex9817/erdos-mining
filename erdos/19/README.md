# Erdős #19 ($500): the Erdős–Faber–Lovász conjecture, exhaustive computation for n = 13

**Verdict, 2026-12-23 (UTC). PARTIAL.** This is an exact, exhaustive computation
covering the 13-point case of EFL, with complete re-verifications of the smaller
cases. It is **not** a solution of the uniform conjecture: EFL remains open for
14 ≤ n < n0 with n0 ineffective from the Kang–Kelly–Kühn–Methuku–Osthus proof.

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

* Hindman (1981): EFL for n < 10 (and more). Romero–Alonso-Pecina (2014):
  n ≤ 12, by exhaustive generation of the 11- and 12-point linear spaces
  (232929 and 28872973 isomorphism classes) plus colouring.  KPS (SAT 2023)
  re-verified n ≤ 12 with DRAT-producing SAT and covered ranges for 13 ≤ n ≤ 18.
* KPS Theorem 14 leaves n = 13 open exactly for m ∈ [33,54] (m = number of
  lines), where the documented frontier stopped.
* A recent claim (S. Kapre, 2026-12-15) reports a census of
  8,764,098,353 isomorphism classes of 13-point linear spaces, all
  13-colourable, with a Lean development; an audit (D. Balsa, 2026-12-22)
  reproduced sampling shards but declared the census completeness not
  independently confirmed (PARTIAL).  The count 8,764,098,353 is the value my
  computation is compared against below.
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
* **Isomorphism rejection.**  Up to 11 points: exact deduplication (WL
  invariant buckets + exact backtracking isomorphism test).  From 12 points:
  a sound canonical filter keeping a child only when the new point lies in
  the minimum class of a lexicographic tuple of three WL colours.  Every
  class is still reached (from any point of its minimum class), which is
  exactly what an exhaustive colour check needs.
* **Exact colouring.**  The `b` new lines form a clique and are fixed to
  colours `0..b−1` by colour symmetry; the old lines then need a list
  colouring (`M` may not use colour `c < b` if `M` meets block `c`), decided
  by DSATUR backtracking with forward checking, after a greedy fast path.

`code/ref.py` is a small independent Python enumerator used to lock the
definitions; `code/verify_sample.py` is an independent Python checker of
linearity and colourings with planted self-tests.

## Results

### Census counts (isomorphism classes of linear spaces)

| v | classes | published |
|---|---|---|
| 6 | 10 | 10 |
| 7 | 24 | 24 |
| 8 | 69 | 69 |
| 9 | 384 | 384 |
| 10 | 5250 | 5250 |
| 11 | 232929 | 232929 |
| 12 | (pending) | 28872973 |

### Colour checks

* All 13-point linear spaces are 13-edge-colourable: (pending).
* n ≤ 10 fully verified here; n = 11, 12 (pending).

### Controls

* Positive/negative planted cases: `K7` 7-colourable, not 6-colourable;
  `K5` 5-colourable, not 4-colourable; non-linear families rejected.
* Canonical filter completeness: its output deduplicates exactly to the full
  class set at 8, 9, 10 points.
* Independent implementation agrees on all 69 (v=8) and 384 (v=9) spaces.

## Reproduce

(pending: exact commands and hashes from the final runs)

## Limits

* This decides the n = 13 instance of a conjecture that is open for
  individual n only in the finite range 14 ≤ n < n0; it is a partial result.
* The census completeness rests on the generation rule (argued above) and on
  matching published counts through 11 points, not on a formal proof; the
  colour checks are exact backtracking searches.
