#!/usr/bin/env python3
"""verify580.py -- independent reimplementation of the Erdos #580 checker.

Written independently of check580.cpp:
  * own graph6 decoder,
  * tree generation by Prufer-sequence enumeration for t <= 8, and by
    leaf extension with a different (min-over-all-roots) canonical form for
    t > 8,
  * a different embedding algorithm (dynamic vertex order at each step,
    candidates in vertex-index order).

Reads graph6 graphs on stdin, prints one verdict line per graph:
    <graph6> <k0> <sat580> <ok580> <satKS> <okKS>
matching check580.cpp --verdicts, so the two outputs can be diffed.

Usage:
    python3 verify580.py [--dump-trees T] < graphs.g6 > verdicts.py.txt
"""

import argparse
import heapq
import itertools
import sys


# ---------------- graph6 ----------------
def parse_graph6(s):
    """Return (n, adjacency bitmasks). Only the n <= 62 form is supported."""
    if not s:
        raise ValueError("empty graph6")
    if s[0] == '~':
        raise ValueError("n > 62 form not supported")
    n = ord(s[0]) - 63
    vals = [ord(c) - 63 for c in s[1:]]
    bits = []
    for v in vals:
        for b in range(5, -1, -1):
            bits.append((v >> b) & 1)
    adj = [0] * n
    idx = 0
    for a in range(n):
        for b in range(a + 1, n):
            if idx < len(bits) and bits[idx]:
                adj[a] |= 1 << b
                adj[b] |= 1 << a
            idx += 1
    return n, adj


# ---------------- trees ----------------
def _edges_from_prufer(seq, t):
    deg = [1] * t
    for x in seq:
        deg[x] += 1
    leaves = [i for i in range(t) if deg[i] == 1]
    heapq.heapify(leaves)
    edges = []
    for x in seq:
        leaf = heapq.heappop(leaves)
        edges.append((min(leaf, x), max(leaf, x)))
        deg[leaf] -= 1
        deg[x] -= 1
        if deg[x] == 1:
            heapq.heappush(leaves, x)
    a = heapq.heappop(leaves)
    b = heapq.heappop(leaves)
    edges.append((min(a, b), max(a, b)))
    return frozenset(edges)


def _canon_min_over_roots(t, edges):
    """Canonical form: minimum over roots of the nested-tuple encoding."""
    adj = [[] for _ in range(t)]
    for a, b in edges:
        adj[a].append(b)
        adj[b].append(a)

    def enc(v, parent):
        kids = [enc(w, v) for w in adj[v] if w != parent]
        kids.sort()
        return '(' + ''.join(kids) + ')'

    return min(enc(r, -1) for r in range(t))


def trees_up_to(tmax):
    """Return list trees[t] = list of edge frozensets, 1-indexed up to tmax."""
    trees = [[] for _ in range(tmax + 1)]
    if tmax >= 1:
        trees[1] = [frozenset()]
    # t <= 7: exhaustive Prufer enumeration, deduped by isomorphism class
    for t in range(2, min(tmax, 7) + 1):
        seen = {}
        for seq in itertools.product(range(t), repeat=t - 2):
            e = _edges_from_prufer(seq, t)
            key = _canon_min_over_roots(t, e)
            if key not in seen:
                seen[key] = e
        trees[t] = list(seen.values())
    # t >= 8: extend by one leaf, dedupe with the same canonical form
    for t in range(8, tmax + 1):
        seen = {}
        for e in trees[t - 1]:
            verts = t - 1
            for v in range(verts):
                e2 = frozenset(e | {(min(v, verts), max(v, verts))})
                key = _canon_min_over_roots(t, e2)
                if key not in seen:
                    seen[key] = e2
        trees[t] = list(seen.values())
    return trees


def dump_trees(tmax):
    trees = trees_up_to(tmax)
    lines = []
    for t in range(1, tmax + 1):
        for e in trees[t]:
            es = sorted(f"{a}-{b}" for a, b in e)
            lines.append(f"t={t} " + " ".join(es) if es else f"t={t}")
    return sorted(lines)


# ---------------- containment ----------------
def contains_tree(n, adj, t, edges):
    """Non-induced subgraph containment of a tree, independent algorithm."""
    if t == 1:
        return True
    tadj = [[] for _ in range(t)]
    for a, b in edges:
        tadj[a].append(b)
        tadj[b].append(a)
    placed = {}
    used = 0

    def bt():
        nonlocal used
        if len(placed) == t:
            return True
        # dynamic choice: unplaced tree vertex with most placed neighbours
        v = max((x for x in range(t) if x not in placed),
                key=lambda x: sum(1 for u in tadj[x] if u in placed))
        need = [placed[u] for u in tadj[v] if u in placed]
        for w in range(n):
            if (used >> w) & 1:
                continue
            if all((adj[w] >> p) & 1 for p in need):
                placed[v] = w
                used |= 1 << w
                if bt():
                    return True
                used &= ~(1 << w)
                del placed[v]
        return False

    return bt()


# ---------------- main ----------------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dump-trees', type=int, default=None)
    args = ap.parse_args()
    if args.dump_trees is not None:
        for line in dump_trees(args.dump_trees):
            print(line)
        return

    cache = {}

    def trees(t):
        if t not in cache:
            cache[t] = trees_up_to(t)[t]
        return cache[t]

    for line in sys.stdin:
        s = line.strip()
        if not s:
            continue
        n, adj = parse_graph6(s)
        deg = [bin(a).count('1') for a in adj]
        sd = sorted(deg, reverse=True)
        m = (n + 1) // 2
        d = (n + 1) // 2
        k0 = sd[m - 1] if 1 <= m <= n else 0

        sat580 = k0 >= d
        ok580 = True
        if sat580:
            for t in range(1, n // 2 + 1):
                for e in trees(t):
                    if not contains_tree(n, adj, t, e):
                        ok580 = False
                        break
                if not ok580:
                    break

        satks = k0 >= 1
        okks = True
        if satks:
            for e in trees(k0):
                if not contains_tree(n, adj, k0, e):
                    okks = False
                    break

        print(s, k0, int(sat580), int(ok580), int(satks), int(okks))


if __name__ == '__main__':
    main()
