#!/usr/bin/env python3
"""split72.py -- recover the unique split of the 72-vertex graph into ten
three-port pieces over Petersen, then re-derive the exact cycle spectrum from
the design and compare it with the published values (control for harness64).

A piece is an induced connected subgraph with exactly 3 boundary edges and
size in {3,7,8} (published multiset: one triangle, three H7, six H8*).
"""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import harness64 as H

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")

def load(path):
    edges = []
    with open(path) as f:
        n, m = map(int, f.readline().split())
        for _ in range(m):
            u, v = map(int, f.readline().split())
            edges.append((u, v))
    return H.Graph(n, edges)

def boundary(g, S):
    b = set()
    for v in S:
        for w in g.rows[v]:
            if w not in S:
                b.add((min(v, w), max(v, w)))
    return b

def piece_candidates(g, start, sizes=(3, 7, 8)):
    """All connected S containing start, size in sizes, boundary exactly 3."""
    out = set()
    maxsize = max(sizes)
    def rec(S):
        b = boundary(g, S)
        if len(S) in sizes and len(b) == 3:
            out.add(frozenset(S))
        if len(S) >= maxsize:
            return
        # prune: each added vertex can reduce the boundary by at most 3
        if len(b) - 3 * (maxsize - len(S)) > 3:
            return
        cand = set()
        for v in S:
            for w in g.rows[v]:
                if w not in S:
                    cand.add(w)
        for w in cand:
            S.add(w)
            rec(S)
            S.remove(w)
    rec({start})
    return out

def main():
    g = load(os.path.join(DATA, "tusar72.txt"))
    print("n,m", g.n, sum(g.deg) // 2)
    multiset = [3, 7, 7, 7, 8, 8, 8, 8, 8, 8]
    remaining = set(range(g.n))
    cache = {}
    def cover(rem, need):
        if not rem:
            return [] if not need else None
        key = (frozenset(rem), tuple(sorted(need)))
        if key in cache:
            return cache[key]
        start = min(rem)
        for size in sorted(set(need)):
            if size not in need:
                continue
            for S in piece_candidates(g, start, sizes=(size,)):
                if not S <= rem:
                    continue
                sub = list(need)
                sub.remove(size)
                r = cover(rem - S, sub)
                if r is not None:
                    cache[key] = [S] + r
                    return cache[key]
        cache[key] = None
        return None
    sol = cover(remaining, multiset)
    print("pieces:", [len(s) for s in sol] if sol else None)
    if not sol:
        return
    piece_of = {}
    for i, S in enumerate(sol):
        for v in S:
            piece_of[v] = i

    # Build pieces with ports = indices of vertices touched by port edges.
    pieces_obj = []
    base_adj = [dict() for _ in range(len(sol))]   # piece -> {neighbor piece: (port_in_i, port_in_j)}
    for i, S in enumerate(sol):
        idx = {v: j for j, v in enumerate(sorted(S))}
        sub_edges = [(idx[u], idx[v]) for u in S for v in g.rows[u] if u < v and v in S]
        pg = H.Graph(len(S), sub_edges)
        ports = []
        for v in sorted(S):
            for w in g.rows[v]:
                if w not in S:
                    j = piece_of[w]
                    ports.append(idx[v])
                    base_adj[i][j] = base_adj[i].get(j, []) + [idx[v]]
        pieces_obj.append(H.Piece(pg, tuple(ports)))
    print("port vertices per piece:", [p.ports for p in pieces_obj])
    lib = H.load_library(os.path.join(DATA, "library9.json"))
    keys = {p.key for p in lib}
    print("all pieces in library up to isomorphism:", all(p.key in keys for p in pieces_obj))

    # base graph on pieces (Petersen): simple, each pair at most one edge?
    bedges = []
    for i in range(len(sol)):
        for j in base_adj[i]:
            if i < j:
                bedges.append((i, j))
    print("base edges:", len(bedges), "base degrees:", sorted(len(x) for x in base_adj))
    bg = H.Graph(len(sol), bedges)
    base = H.Base(bg)
    assign = []
    for i in range(len(sol)):
        pm = [None, None, None]
        for ei, j in enumerate(base.inc[i]):
            vs = base_adj[i][j]
            pm[ei] = pieces_obj[i].ports.index(vs[0])
        assign.append((pieces_obj[i], tuple(pm)))
    dc = H.design_counts(base, assign)
    total = sum(dc.values())
    print("design total cycles:", total, " at 32:", dc.get(32, 0), " at 64:", dc.get(64, 0))
    print("published:            5777632791      682110         2329629")
    print("lengths:", sorted(dc))

if __name__ == "__main__":
    main()
