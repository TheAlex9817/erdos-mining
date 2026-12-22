#!/usr/bin/env python3
"""Independent re-implementation (no shared code with check128.c) of the
finite check for Erdős #128.

Reads graph6 graphs from stdin (e.g. from `geng -t -q n`) and reports any
graph G on n vertices for which EVERY vertex subset V' with 2|V'|+1 >= n
spans more than n^2/50 edges (i.e. 50*e(V') > n^2).  Such a graph is a
counterexample to Erdős #128 provided it is triangle-free (the caller
generates triangle-free graphs).

Also contains self-tests: `--selftest` checks the graph6 decoder on known
graphs and verifies the two tightness examples C5[2] and the Petersen graph
(both n = 10, minimum over half-sets equal to 2 = n^2/50).
"""
import sys
from itertools import combinations


def decode_g6(s):
    s = s.strip()
    assert not s.startswith(">")
    data = [ord(c) - 63 for c in s]
    n = data[0]
    bits = []
    for val in data[1:]:
        for k in range(5, -1, -1):
            bits.append((val >> k) & 1)
    adj = [set() for _ in range(n)]
    idx = 0
    for v in range(1, n):
        for w in range(v):
            if idx < len(bits) and bits[idx]:
                adj[v].add(w)
                adj[w].add(v)
            idx += 1
    return adj


def min_half_edges(adj):
    n = len(adj)
    m = n // 2
    best = None
    for S in combinations(range(n), m):
        Ss = set(S)
        e = sum(len(adj[v] & Ss) for v in S) // 2
        if best is None or e < best:
            best = e
            if e == 0:
                break
    return best


def is_triangle_free(adj):
    return all(not (adj[u] & adj[v]) for u in range(len(adj)) for v in adj[u] if u < v)


def c5_blowup(sizes):
    part = []
    for i, s in enumerate(sizes):
        part += [i] * s
    n = len(part)
    adj = [set() for _ in range(n)]
    for u in range(n):
        for v in range(u + 1, n):
            if (part[u] - part[v]) % 5 in (1, 4):
                adj[u].add(v)
                adj[v].add(u)
    return adj


def petersen():
    adj = [set() for _ in range(10)]
    edges = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0),
             (0, 5), (1, 6), (2, 7), (3, 8), (4, 9),
             (5, 7), (7, 9), (9, 6), (6, 8), (8, 5)]
    for u, v in edges:
        adj[u].add(v)
        adj[v].add(u)
    return adj


def selftest():
    # graph6 decoder on K4 = "C~"
    K4 = decode_g6("C~")
    assert [len(x) for x in K4] == [3, 3, 3, 3] and all(K4[u] == set(range(4)) - {u} for u in range(4))
    c52 = c5_blowup((2, 2, 2, 2, 2))
    assert is_triangle_free(c52) and min_half_edges(c52) == 2
    P = petersen()
    assert is_triangle_free(P) and min_half_edges(P) == 2
    print("selftest OK: decoder K4; C5[2] and Petersen are triangle-free with min half-set edges 2 = 10^2/50")


def main():
    if "--selftest" in sys.argv:
        selftest()
        return
    checked = 0
    hits = 0
    for line in sys.stdin:
        line = line.strip()
        if not line or line.startswith(">"):
            continue
        adj = decode_g6(line)
        n = len(adj)
        need = n * n // 50 + 1
        e = min_half_edges(adj)
        checked += 1
        if e >= need:
            hits += 1
            print(f"COUNTEREXAMPLE n={n} min={e} need>={need} {line}")
    print(f"checked {checked} graphs, {hits} counterexamples", file=sys.stderr)


if __name__ == "__main__":
    main()
