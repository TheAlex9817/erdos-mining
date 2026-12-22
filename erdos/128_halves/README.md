# Erdős #128: exhaustive search for a counterexample up to n = 14

**Problem (erdosproblems.com/128, prize $250).** Let `G` be a graph with `n`
vertices such that every induced subgraph on at least `n/2` vertices has more
than `n^2/50` edges. Must `G` contain a triangle?

The exact finite statement used here is the one formalized in Formal
Conjectures (`FormalConjectures/ErdosProblems/128.lean`):

> for every finite graph `G` on `n` vertices, if every vertex set `V'` with
> `2 * |V'| + 1 >= n` satisfies `50 * e(G[V']) > n^2`, then `G` contains a
> triangle.

Equivalently (contrapositive): every triangle-free graph on `n` vertices has a
vertex set `V'` with `2|V'| + 1 >= n` and `50 * e(G[V']) <= n^2`.

**Result.** There is no counterexample with at most 14 vertices: for every
`n <= 14` and every triangle-free graph `G` on `n` vertices, some `V'` with
`|V'| = floor(n/2)` spans at most `n^2/50` edges. This is an exact exhaustive
computation over graph isomorphism classes, not a random search.

This does **not** prove or disprove the conjecture; it only pushes the verified
frontier of the finite search. n = 15 already has 14,232,552,452 triangle-free
graphs (OEIS A006785), out of reach for exhaustive enumeration here.

## Method

* `e(G[V'])` is monotone under adding vertices, so it suffices to check
  `|V'| = floor(n/2)`.
* All triangle-free graphs are generated with nauty's `geng -t` (version
  2.9.3), one representative per isomorphism class.
* For n = 13 and n = 14 only graphs with many edges are generated. If every
  `floor(n/2)`-subset spans at least `r = floor(n^2/50)+1` edges, then
  averaging over all subsets gives `e(G) * C(n-2, m-2) >= r * C(n, m)` with
  `m = floor(n/2)`, i.e. `e >= 21` for n = 13 and `e >= 18` for n = 14.
  Graphs below the bound cannot be counterexamples, so nothing is lost.
* `check128.c` decodes graph6 and enumerates all `m`-subsets, exiting as soon
  as one with fewer than `r` edges is found (the decision is exact: a
  counterexample requires every subset to have at least `r` edges).

## Files

* `check128.c` - exhaustive checker (graph6 on stdin).
* `verify_independent.py` - independent Python checker with the same
  interface, plus `--selftest` (graph6 decoder on K4; C5[2] and Petersen are
  triangle-free with minimum half-set count exactly 2 = 10^2/50).
* `run_exhaustive.sh` - reproduces all runs (`GENG=/path/to/geng`).
* `results/summary.txt` - commands, counts and observed output.

## Reproducing

```
GENG=/path/to/nauty2_9_3/geng ./run_exhaustive.sh
```

Observed (see `results/summary.txt`):

| n | triangle-free graphs | checked | counterexamples |
|---|---|---|---|
| 8 | 410 | 410 | 0 |
| 9 | 1897 | 1897 | 0 |
| 10 | 12172 | 12172 | 0 |
| 11 | 105071 | 105071 | 0 |
| 12 | 1262180 | 1262180 | 0 |
| 13 | 20797002 | 12527022 (e >= 21) | 0 |
| 14 | 467871369 | 463832500 (e >= 18) | 0 |

## Controls

* The generated counts for n <= 13 match OEIS A006785.
* The C and the independent Python checker agree on the exact minimum for all
  12172 graphs at n = 10.
* `C5[2]` (the balanced blow-up of a 5-cycle) has minimum 2 = 10^2/50, so the
  constant 1/50 is attained at n = 10.

## What is known

The best published bound for the constant is far from 1/50 (Razborov's
27/1024 = 0.0263, and a claimed 131/5000 conditional refinement); C5 blow-ups
show that 1/50 cannot be replaced by a smaller constant if the conjecture is
true. This computation adds exact evidence at small orders only.
