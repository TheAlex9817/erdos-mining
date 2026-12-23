#!/usr/bin/env python3
"""Exact verifier for Erdos problem #128.

Problem: let G be a graph on n vertices such that every induced subgraph on
at least floor(n/2) vertices has more than n^2/50 edges.  Must G contain a
triangle?

All arithmetic is exact integer arithmetic.  A graph is a list of adjacency
bitmasks `adj` with adj[v] the 64-bit-neighbour mask of v (bit w set iff vw is
an edge).

Key reduction (proved in report.md, Lemma 1): the condition on *every*
subset of size >= k (k = floor(n/2)) is equivalent to the condition on every
subset of size exactly k, because the average of e(T) over the k-subsets T of
a larger S is e(S) * C(|S|-2, k-2) / C(|S|, k) <= e(S).

Usage:
    python3 verify128.py --graph edges.txt          # one edge per line "u v"
    python3 verify128.py --demo
"""
import argparse
import itertools
import json
import sys


def n_vertices(adj):
    return len(adj)


def from_edges(n, edges):
    adj = [0] * n
    for u, v in edges:
        assert u != v, "self loop"
        assert not (adj[u] >> v) & 1, "duplicate edge"
        adj[u] |= 1 << v
        adj[v] |= 1 << u
    return adj


def edge_list(adj):
    return [(u, v) for u in range(len(adj)) for v in range(u + 1, len(adj)) if (adj[u] >> v) & 1]


def edge_count(adj):
    return sum(bin(a).count("1") for a in adj) // 2


def triangle_count(adj):
    t = 0
    for v in range(len(adj)):
        nv = adj[v] & ~((1 << (v + 1)) - 1)  # neighbours above v
        w = nv
        while w:
            b = w & -w
            u = b.bit_length() - 1
            t += bin(adj[u] & nv).count("1")
            w ^= b
    return t


def is_triangle_free(adj):
    return triangle_count(adj) == 0


def k_of(n):
    return n // 2


def threshold(n):
    """Smallest integer t with t > n^2/50 (strict integer form)."""
    return n * n // 50 + 1


def min_edges_over_k_subsets(adj, k=None, want_argmin=True):
    """Exact min of e(S) over all k-subsets S, with branch and bound.

    Returns (min_e, argmin_S).  Exponential in the worst case; intended for
    the small n of this problem.
    """
    n = len(adj)
    if k is None:
        k = k_of(n)
    best = [1 << 60, None]
    order = sorted(range(n), key=lambda v: -bin(adj[v]).count("1"))

    def dfs(pos, chosen, cur_edges):
        # chosen: list of vertices; cur_edges: e(chosen)
        if len(chosen) == k:
            if cur_edges < best[0]:
                best[0] = cur_edges
                best[1] = tuple(chosen)
            return
        if pos == n:
            return
        if n - pos < k - len(chosen):
            return
        # prune: every further vertex adds >= 0 edges, so cur_edges is a
        # lower bound for any completion
        if cur_edges >= best[0]:
            return
        v = order[pos]
        # branch 1: take v
        add = 0
        for u in chosen:
            if (adj[u] >> v) & 1:
                add += 1
        dfs(pos + 1, chosen + [v], cur_edges + add)
        # branch 2: skip v
        dfs(pos + 1, chosen, cur_edges)

    dfs(0, [], 0)
    return best[0], best[1]


def check128(n, edges, verbose=True):
    adj = from_edges(n, edges)
    k = k_of(n)
    t = threshold(n)
    tri = triangle_count(adj)
    m = edge_count(adj)
    me, arg = min_edges_over_k_subsets(adj, k)
    ok = (tri == 0) and (me >= t)
    if verbose:
        print(f"n={n} k={k} edges={m} triangles={tri}")
        print(f"threshold: e(S) > n^2/50 = {n*n/50:.6f}  <=>  e(S) >= {t}")
        print(f"min over k-subsets: e(S)={me} at S={sorted(arg)}")
        print(f"triangle-free: {tri == 0}; condition holds: {me >= t}")
        print(f"COUNTEREXAMPLE (no triangle, condition holds): {ok}")
    return {"n": n, "k": k, "m": m, "triangles": tri, "t": t, "min_e": me,
            "argmin": sorted(arg) if arg else None, "counterexample": ok}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--graph", help="file with one edge 'u v' per line, vertices 0-based")
    ap.add_argument("--n", type=int, help="number of vertices (default: max id + 1)")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    if args.graph:
        edges = []
        for line in open(args.graph):
            line = line.split("#")[0].strip()
            if not line:
                continue
            u, v = map(int, line.split())
            edges.append((u, v))
        n = args.n or (max(max(e) for e in edges) + 1 if edges else 0)
        res = check128(n, edges)
        if args.json:
            print(json.dumps(res))
    else:
        demo()


def demo():
    # Petersen graph, n = 10: known extremal example, min over 5-sets = 2 = n^2/50.
    pet_edges = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0),
                 (0, 5), (1, 6), (2, 7), (3, 8), (4, 9),
                 (5, 7), (7, 9), (9, 6), (6, 8), (8, 5)]
    check128(10, pet_edges)
    print()
    # C5 blow-up with parts of size 2 (n = 10)
    parts = [2, 2, 2, 2, 2]
    edges = []
    off = [0]
    for a in parts:
        off.append(off[-1] + a)
    for i in range(5):
        j = (i + 1) % 5
        for u in range(off[i], off[i + 1]):
            for v in range(off[j], off[j + 1]):
                edges.append((u, v))
    check128(10, edges)


if __name__ == "__main__":
    main()
