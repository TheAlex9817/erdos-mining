#!/usr/bin/env python3
"""Exact integer min over k-sets for blow-ups of a triangle-free base graph.

For base B (p vertices, edges E) and part sizes a_1..a_p (sum n), the minimum of
e(S) over all |S| = k subsets is

    min { sum_{ij in E} c_i c_j : 0 <= c_i <= a_i integer, sum c_i = k }.

k-sets of a blow-up are exactly described by the counts c_i, so this is the
exact minimum.  The integer program is solved by exhaustive DFS with pruning
(partial cost >= best).

If that minimum exceeds n^2/50, the blow-up is a counterexample to Erdos #128.
"""
import sys
from functools import lru_cache


def exact_min(base_edges, p, parts, k):
    best = [10**18, None]
    Eset = {(min(i, j), max(i, j)) for i, j in base_edges}
    # order parts by degree in base to prune early
    deg = [0] * p
    for i, j in base_edges:
        deg[i] += 1
        deg[j] += 1
    order = sorted(range(p), key=lambda v: -deg[v])
    c = [0] * p

    def dfs(idx, remaining, cost):
        if cost >= best[0]:
            return
        if idx == p:
            if remaining == 0:
                best[0] = cost
                best[1] = c[:]
            return
        v = order[idx]
        # contribution of assigning c[v] = t: t * sum_{u assigned already, u~v} c[u]
        # (edges to unassigned vertices counted when those are assigned)
        w = sum(c[u] for u in range(p) if u != v and (min(u, v), max(u, v)) in Eset)
        hi = min(parts[v], remaining)
        for t in range(hi, -1, -1):
            c[v] = t
            dfs(idx + 1, remaining - t, cost + t * w)
        c[v] = 0

    dfs(0, k, 0)
    return best[0], best[1]


def c5_edges():
    return [(i, (i + 1) % 5) for i in range(5)]


def petersen_edges():
    return [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0), (0, 5), (1, 6), (2, 7), (3, 8),
            (4, 9), (5, 7), (7, 9), (9, 6), (6, 8), (8, 5)]


def main():
    for name, E, p in [("C5", c5_edges(), 5), ("Petersen", petersen_edges(), 10)]:
        print(f"== {name} blow-up, equal parts ==")
        for n in range(5 if p == 5 else 10, 61):
            if n % p:
                continue
            m = n // p
            parts = [m] * p
            k = n // 2
            val, c = exact_min(E, p, parts, k)
            thr = n * n // 50 + 1
            flag = "COUNTEREXAMPLE" if val >= thr else ""
            print(f"n={n:3d} k={k:3d} parts={m:2d} min={val:5d} threshold={thr:5d} slack={val - (n*n/50):8.2f} counts={c} {flag}")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
