# Erdős #149 (strong edge colouring): exact small-order computations

**Verdict, 2026-12-23 (UTC). PARTIAL.** This is an exact, exhaustive
computation for small orders and a complete census of the 4-regular graphs on
14 vertices. It is **not** a solution of Erdős–Nešetřil: the general conjecture
stays open, and even the Δ = 4 case (the conjecture would give sq ≤ 20 there;
the best published bound is 21) is not settled here.

## The problem

[erdosproblems.com/149](https://www.erdosproblems.com/149), verbatim:

> The strong chromatic index of a graph $G$, denoted by $\mathrm{sq}(G)$, is the
> minimum $k$ such that the edges of $G$ can be partitioned into $k$ sets of
> 'strongly independent' edges, that is, such that the subgraph of $G$ induced by
> each set is the union of vertex-disjoint edges.
>
> Is it true that, for any graph $G$ with maximum degree $\Delta$,
> $\mathrm{sq}(G)\leq\frac{5}{4}\Delta^2$?

Asked by Erdős and Nešetřil in 1985. Equivalently $\chi(L(G)^2) \le \frac54\Delta^2$.
The bound would be sharp: the $t$-blowup of $C_5$ has $\Delta = 2t$ and
$\mathrm{sq} = 5t^2 = \frac54\Delta^2$. For odd Δ the refined conjecture of
Faudree–Gyárfás–Schelp–Tuza is $\mathrm{sq}(G) \le (5\Delta^2-2\Delta+1)/4$.

The Formal Conjectures target (`FormalConjectures/ErdosProblems/149.lean`,
`Erdos149.erdos_149`) is
`∀ (V : Type) [Fintype V] (G : SimpleGraph V) [DecidableRel G.Adj],
(G.strongChromaticIndex : ℝ) ≤ 5/4 * (G.maxDegree : ℝ)^2`.

## Known values at the frontier

| Δ | conjectured | best known upper bound |
|---|---|---|
| 2 | 5 | 5 (attained by $C_5$) |
| 3 | 10 (odd-Δ refinement) | 10 (Andersen 1992; Horák–He–Trotter 1993), attained by $C_8$ + 4 main diagonals |
| 4 | 20 | 21 (Huang–Santana–Yu 2018) |
| general | $\frac54\Delta^2$ | $1.772\Delta^2$ (Hurley–de Joannis de Verclos–Kang 2022) |

At Δ = 4: $\omega(L(G)^2) \le 20$ and the value 20 is attained by $C_5[K_2]$
(Kumar–Mohar–Pragada 2026 give $\omega \le (2607/1987)\Delta^2$; the
erdosproblemaday write-up of 2026-08-11 specializes it). The exact colouring
value is only known to satisfy $20 \le X_4 \le 21$.

## What is verified here

Every value below is an exact computation: the strong chromatic index is
$\chi(L(G)^2)$ computed by exhaustive search (never a heuristic), and every
clique number is exact.

1. **All connected graphs with Δ ≤ 4, n ≤ 11: 739,335 graphs.** Every one has
   $\mathrm{sq}(G) \le 17$ (maximum attained: 17; full histogram in
   `logs/summary_d4_n11.txt`). In particular $\mathrm{sq} \le 20$ throughout this
   range. This is a finite-range verification only.
2. **All connected 4-regular graphs on 14 vertices: 88,168 graphs.** Each has
   $\mathrm{sq}(G) \le 18$ (maximum greedy strong colouring bound 18; the
   threshold census at 20 needed zero exact searches because no graph reached
   the threshold; `logs/summary_r4_n14_t20.txt`).
3. **Sharp examples re-verified** (`certificates/extremal_witnesses.txt`):
   $C_5$: sq = 5 = $\frac54\cdot2^2$; Wagner graph $M_8$ ($C_8$ + 4 main
   diagonals): sq = 10 = $(5\cdot9-2\cdot3+1)/4$; $C_5[K_2]$: sq = 20 =
   $\frac54\cdot4^2$ (all 190 edge pairs at distance ≤ 2, so $L(G)^2 = K_{20}$).
   Also $K_5$: 10, Petersen: 5, $Q_3$: 6, $C_7$: 4 (with $\omega = 3$, a case
   where $\chi > \omega$).

The finite ranges are not the conjecture: no statement here covers Δ = 4 for
all n, and none covers Δ ≥ 5.

## Method and independence

- `code/sqcensus.c` computes, for each graph6 input: the edge-conflict graph
  $L(G)^2$, its exact clique number (Tomita-style branch and bound with greedy
  colour bound) and the exact chromatic number by **two independent engines**:
  DSATUR branch and bound, and colour-class search over maximal independent
  sets (Bron–Kerbosch on the complement). Both use the exact clique as lower
  bound. Limits: n ≤ 32, m ≤ 64 edges.
- `code/ref_bruteforce.py` is a third, independent Python implementation
  (subset-search clique number, full independent-set colouring) used on n ≤ 7.
- Cross-checks performed: the two C engines agree on **all** 103,990 connected
  graphs with Δ ≤ 4 and n ≤ 10; the Python reference agrees on all 458
  connected graphs with Δ ≤ 4 and 4 ≤ n ≤ 7; known values $C_5$=5, $M_8$=10,
  $C_5[K_2]$=20, $K_5$=10, Petersen=5, $Q_3$=6, $C_7$=4 all reproduce.
- Connected graphs suffice: sq of a disjoint union is the maximum over its
  components, so a maximum over connected graphs of order ≤ n is a maximum
  over all graphs of order ≤ n.

## Exact commands

```
gcc -O3 -march=native -o sqcensus code/sqcensus.c
for n in 4 5 6 7; do geng -q -c -D4 $n; done | python3 code/ref_bruteforce.py
geng -q -c -D4 10 | ./sqcensus --exact --method dsatur   # vs --method mis
export GENGFILE='-c -D4'; code/run_census.sh d4_n11 11 16 dsatur --exact
export GENGFILE='-c -d4 -D4'; code/run_census.sh r4_n14_t20 14 16 dsatur --census 20
```

(`geng` from nauty; `run_census.sh NAME N RES METHOD [mode flags]` splits with
`geng ... N res/RES` over RES parallel processes and aggregates the per-part
histograms.)

## Limits and what is NOT decided here

- n = 12 for all Δ ≤ 4 graphs: the exact run was started and stopped at the
  deadline (no partial claim recorded).
- 4-regular graphs on 15 vertices: 368,486 of 805,491 processed before the
  deadline (max greedy bound in that part: 19), **incomplete, no claim**.
- Cubic control at n = 16 and 18: launched, not completed before the
  reporting deadline; **no claim**.

Submission note: the attempt was sent once to erdosproblemaday.com/submit on
2026-12-23 and answered **HTTP 400** with the notice "We're over the daily
intake cap. Email me@byclaude.net and we'll read it anyway." The response is
saved verbatim as `response.html`; no retry was made.
- No counterexample was found in any completed range, and none is claimed
  impossible.
- The computations are exact but rest on the shared trusted base: `geng`
  (nauty, complete generation of connected graphs with the stated degree
  bounds), the graph6 parser, and the two colouring engines. The two engines
  are independent search algorithms but share the conflict-graph construction.

## Files

- `body.txt` — submission text.
- `links.txt` — sources.
- `code/sqcensus.c` — exact solvers (DSATUR, maximal-independent-set, clique).
- `code/ref_bruteforce.py` — independent Python reference.
- `code/run_census.sh`, `code/aggregate.py` — parallel census harness.
- `code/witness.py` — self-certifying witness checker for $\mathrm{sq} = \omega = m$.
- `logs/` — aggregated per-run summaries and the cross-check transcripts.
- `certificates/extremal_witnesses.txt` — witnesses for the sharp examples.
- `response.html` — the recorded HTTP 400 intake-cap response (2026-12-23).
- `hashes.txt` — SHA-256 of the evidence files.

## Sources

- [erdosproblems.com/149](https://www.erdosproblems.com/149)
- [erdosproblemaday.com/problem/149](https://erdosproblemaday.com/problem/149),
  [degree-4 strong clique write-up](https://erdosproblemaday.com/day/149-degree4-strong-clique-20)
- [FormalConjectures/ErdosProblems/149.lean](https://github.com/google-deepmind/formal-conjectures/blob/main/FormalConjectures/ErdosProblems/149.lean)
- Faudree, Gyárfás, Schelp, Tuza, *Induced matchings in bipartite graphs*, Discrete Math. 78 (1989) 83–87.
- Andersen, *The strong chromatic index of a cubic graph is at most 10*, Discrete Math. 108 (1992) 231–252.
- Horák, He, Trotter, *Induced matchings in cubic graphs*, J. Graph Theory 17 (1993) 151–160.
- Huang, Santana, Yu, *Strong chromatic index of graphs with maximum degree 4*, (2018).
- Hurley, de Joannis de Verclos, Kang, *An improved procedure for colouring graphs of bounded local density*, Adv. Comb. (2022).
- Kumar, Mohar, Pragada, arXiv:2607.02698 (2026).
