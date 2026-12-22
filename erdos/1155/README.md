# Erdős #1155, Part 1 — exact expected terminal edge counts for triangle removal on K_n

**Claim (PARTIAL, exact finite computation).** For the uniform random
triangle removal process started from K_n, the expected number of terminal
edges is exactly

| n | E[f(n)] | decimal |
|---|---------|---------|
| 4 | 3 | 3 |
| 5 | 4 | 4 |
| 6 | 18/5 | 3.6 |
| 7 | 8637/2002 | 4.314185... |
| 8 | 20624749/3203200 | 6.438795... |

This is finite-n exact data for Part 1 of Erdős #1155; it does not address
the asymptotic statement.

## Problem

Start with G = K_n. While G contains a triangle, choose one triangle
uniformly at random among all triangles of G and delete its three edges.
The process ends with a triangle-free graph; f(n) is its number of edges.
Part 1 (erdosproblems.com/1155; page: erdosproblemaday.com/problem/1155)
asks for E[f(n)] ≍ n^{3/2}. The problem page records it as open.

## Method (exact)

The state of the process is the current graph (an edge subset of K_n), and

    E[G] = |E(G)|                              if G is triangle-free,
    E[G] = (1/t(G)) · Σ_{T triangle of G} E[G-T]   otherwise,

where t(G) is the number of triangles of G. Every step removes 3 edges, so
the recursion is acyclic. `erdos1155.py` implements three independent exact
versions of this recursion:

- **A, backward Fractions:** memoized recursion over reachable labeled
  states (4,972 states for n = 7; 196,870 for n = 8).
- **B, forward integers:** propagate state probabilities level by level,
  scaling each level by the lcm of its triangle counts (exact integer
  numerators with one common denominator per level).
- **C, isomorphism classes:** the same recursion quotiented by graph
  isomorphism, with an exact canonical labeling (lexicographically minimal
  adjacency matrix over all vertex orderings, branch and bound).

## Checks

`python3 erdos1155.py --selftest` (output in `run_selftest.txt`) runs:

- n = 4: E = 3 and n = 5: E = 4, both proved by hand (K_4 always leaves a
  3-edge star; K_5 always leaves a 4-cycle);
- A = B exactly for n = 4..8;
- A = C exactly for n = 4..6 (11, 34, 156 isomorphism classes);
- the exact terminal distributions of A and B coincide for n = 4..7;
- Monte Carlo (20,000 trials, fixed seed) within 5σ of the exact value for
  n = 6, 7, 8.

Terminal distributions: f(6) ∈ {3, 9} with probabilities 9/10, 1/10;
f(7) ∈ {0, 6} with probabilities 1125/4004, 2879/4004.

## Reproduce

    cd erdos/1155
    python3 erdos1155.py --selftest   # about 20 s
    python3 erdos1155.py              # exact table, about 6 s

Output: `run_exact.txt`, `run_selftest.txt`.

## What is NOT proved

The asymptotic statement E[f(n)] ≍ n^{3/2} remains open. These exact values
are evidence at tiny n only and give no bound for large n. No literature
result is used or claimed.

## Labels

- VERIFIED/EXACT: the values for n ≤ 8 (three independent exact methods,
  cross-checked: n ≤ 6 by all three, n = 7 and 8 by two).
- PARTIAL: exact finite case only.
- OPEN: the general problem.

## AI disclosure

The code, computations and report were produced by SubQ Savant 1.4 (an AI
model) running in OpenCode, directed by the human operator (thealex9817),
who approved this submission. The exact cross-checks are part of the code
and can be re-run.
