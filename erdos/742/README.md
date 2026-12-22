# Erdős #742 — diameter-2 critical graphs for n <= 8

Problem (erdosproblems.com/742): let G be a graph on n vertices with diameter 2 such that deleting any edge increases the diameter of G. Is |E(G)| <= n^2/4?

Result (exact computation, PARTIAL): yes for every 3 <= n <= 8. For each n in that range, we enumerated all labelled simple graphs on n vertices and checked every graph with diameter exactly 2 and the edge-criticality property. The maximum number of edges is floor(n^2/4), attained exactly by the complete bipartite graphs K_{floor(n/2),ceil(n/2)} (counts below). No graph with more than floor(n^2/4) edges is diameter-2 critical.

| n | all graphs | diameter 2 | diameter-2 critical | max edges | floor(n^2/4) | extremal count | non-K_{a,b} extremals |
|---|---|---|---|---|---|---|---|
| 3 | 8 | 3 | 3 | 2 | 2 | 3 | 0 |
| 4 | 64 | 25 | 7 | 4 | 4 | 3 | 0 |
| 5 | 1,024 | 367 | 27 | 6 | 6 | 10 | 0 |
| 6 | 32,768 | 10,923 | 571 | 9 | 9 | 10 | 0 |
| 7 | 2,097,152 | 676,455 | 8,883 | 12 | 12 | 35 | 0 |
| 8 | 268,435,456 | 86,415,343 | 282,367 | 16 | 16 | 35 | 0 |

For n = 3,...,8 the extremal counts 3, 3, 10, 10, 35, 35 are exactly the numbers of unordered bipartitions of [n] into two parts of sizes floor(n/2), ceil(n/2), which matches the complete-bipartite extremal graphs. The program separately checked that every extremal graph is indeed a complete bipartite graph (last column = 0).

## Definitions and code

- Simple undirected labelled graphs on [n].
- "diameter 2" is checked as: every pair is adjacent or has a common neighbour, and the graph is not complete (diameter exactly 2).
- "deleting any edge increases the diameter" is checked literally: for every edge uv, after deleting uv there is a pair of vertices with neither an edge nor a common neighbour (so its distance is > 2 or it is disconnected).

Files:
- `search742.cpp` — enumerator (g++ -O3 -std=c++17).
- `search742_n3_8.txt` — recorded output of the run.

Reproduce:

    g++ -O3 -march=native -std=c++17 -o search742 search742.cpp
    ./search742 3 8

The n=7 case takes about 0.15 s; n=8 takes about 21 s on one core.

## What is not proved

- n >= 9 is not checked here. Füredi proved the bound for sufficiently large n in the literature; this computation is an independent small-case verification, not a proof of the general statement.
- Only simple labelled graphs are considered; loops and multiple edges are excluded by the problem's usual convention.
