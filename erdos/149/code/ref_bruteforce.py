#!/usr/bin/env python3
"""ref_bruteforce.py - independent reference for sq(G) and omega(L(G)^2).

Deliberately written in a different style from the C solvers:
  * conflict graph built directly from vertex adjacency sets in Python;
  * omega by plain subset search over edges (small graphs only);
  * chi by recursive colouring over *all* independent sets of the conflict
    graph (colour-class branching on the lowest uncoloured edge), with only
    the trivial colour-symmetry break.

Usage: ref_bruteforce.py < graphs.g6   (one graph6 per line)
Prints "graph6 chi omega" per graph.
Limit: at most 20 edges (subset clique search).
"""
import sys


def parse_graph6(s):
    s = s.strip()
    if not s or s.startswith('>>'):
        return None
    if s[0] == '~':
        raise ValueError('n >= 63 unsupported')
    n = ord(s[0]) - 63
    bits = []
    for ch in s[1:]:
        val = ord(ch) - 63
        for k in range(5, -1, -1):
            bits.append((val >> k) & 1)
    edges = []
    idx = 0
    for j in range(1, n):
        for i in range(j):
            if idx < len(bits) and bits[idx]:
                edges.append((i, j))
            idx += 1
    return n, edges


def conflict_graph(n, edges):
    adj = [set() for _ in range(n)]
    for (u, v) in edges:
        adj[u].add(v)
        adj[v].add(u)
    closed = [adj[u] | {u} for u in range(n)]
    m = len(edges)
    conf = [set() for _ in range(m)]
    for e in range(m):
        a, b = edges[e]
        reach = closed[a] | closed[b]
        for f in range(m):
            if f == e:
                continue
            c, d = edges[f]
            if c in reach or d in reach:
                conf[e].add(f)
    return conf


def omega(conf):
    m = len(conf)
    best = 0
    for mask in range(1 << m):
        if bin(mask).count('1') <= best:
            continue
        ok = True
        verts = [i for i in range(m) if mask >> i & 1]
        for i in verts:
            for j in verts:
                if i != j and j not in conf[i]:
                    ok = False
                    break
            if not ok:
                break
        if ok:
            best = len(verts)
    return best


def independent_sets(conf, vertices):
    """All independent subsets of `vertices` (as frozensets), via recursion."""
    vertices = list(vertices)
    out = []

    def rec(k, cur):
        if k == len(vertices):
            out.append(frozenset(cur))
            return
        v = vertices[k]
        if not (conf[v] & cur):
            cur.add(v)
            rec(k + 1, cur)
            cur.discard(v)
        rec(k + 1, cur)

    rec(0, set())
    return out


def chi(conf, m, lower):
    best = [m if m else 0]
    indep = independent_sets(conf, range(m))

    def rec(remaining, k):
        if k >= best[0]:
            return
        if not remaining:
            best[0] = k
            return
        if k + 1 >= best[0] and not remaining:
            return
        v = min(remaining)
        for I in indep:
            if v in I and I <= remaining:
                rec(remaining - I, k + 1)

    rec(frozenset(range(m)), 0)
    return best[0]


def main():
    for line in sys.stdin:
        parsed = parse_graph6(line)
        if parsed is None:
            continue
        n, edges = parsed
        if len(edges) > 20:
            print(line.strip(), 'SKIP-too-many-edges')
            continue
        conf = conflict_graph(n, edges)
        w = omega(conf)
        c = chi(conf, len(edges), w)
        print(line.strip(), 'chi=%d omega=%d' % (c, w))


if __name__ == '__main__':
    main()
