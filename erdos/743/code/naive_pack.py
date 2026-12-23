#!/usr/bin/env python3
"""Independent naive packing check for one small instance.

Usage: naive_pack.py <n> <file with one tree per line: k u1 v1 ...>
Prints SAT with mapping, or UNSAT.  Deliberately simple/different from solver.cpp.
"""
import sys

def parse(path):
    trees = []
    for line in open(path):
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        t = list(map(int, line.split()))
        k = t[0]
        edges = [(t[i], t[i+1]) for i in range(1, len(t), 2)]
        adj = [set() for _ in range(k)]
        for u, v in edges:
            adj[u].add(v)
            adj[v].add(u)
        trees.append((k, edges, adj))
    return trees

def solve(n, trees, rem, ti, mapping):
    if ti == len(trees):
        return True
    k, edges, adj = trees[ti]
    # order vertices BFS from 0
    order, par = [0], [-1]
    seen = {0}
    for v in order:
        for w in sorted(adj[v]):
            if w not in seen:
                seen.add(w)
                order.append(w)
                par.append(order.index(v))
    pos = [None]*k
    used = set()
    def rec(idx):
        if idx == k:
            saved = []
            ok = True
            for (u, v) in edges:
                a, b = pos[u], pos[v]
                if b not in rem[a]:
                    ok = False
                    break
                rem[a].discard(b); rem[b].discard(a); saved.append((a, b))
            if ok and solve(n, trees, rem, ti+1, mapping):
                mapping.append([pos[v] for v in range(k)])
                return True
            for (a, b) in saved:
                rem[a].add(b); rem[b].add(a)
            return False
        u = order[idx]
        if par[idx] < 0:
            cand = range(n)
        else:
            cand = sorted(rem[pos[par[idx]]])
        for w in cand:
            if w in used:
                continue
            pos[u] = w
            used.add(w)
            if rec(idx+1):
                return True
            used.discard(w)
        return False
    return rec(0)

def main():
    n = int(sys.argv[1])
    trees = parse(sys.argv[2])
    total = sum(e for (k, edges, adj) in trees for e in [len(edges)])
    assert total == n*(n-1)//2, (total, n*(n-1)//2)
    rem = [set(range(n)) - {v} for v in range(n)]
    mapping = []
    ok = solve(n, trees, rem, 0, mapping)
    print("SAT" if ok else "UNSAT")
    if ok:
        for m in reversed(mapping):
            print(m)

if __name__ == "__main__":
    main()
