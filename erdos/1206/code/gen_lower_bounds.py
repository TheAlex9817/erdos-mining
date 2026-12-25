#!/usr/bin/env python3
"""Greedy hitting-set / Sidon-subset witnesses for N=444..500.

Starting from the certified minimum hitting set D (size 89) that works
through N=443, extend D greedily to hit all new collision quadruples at
each N and remove redundant vertices.  The complement A is an explicit
Sidon subset, hence a verified lower bound a(N) >= |A|.  These are lower
bounds only, not exact values beyond 443.
"""
import collections, json, os, sys

ROOT = "/home/alexis/Documentos/git/General/erdos/1206"

def quads(M):
    d = collections.defaultdict(list)
    for a in range(1, M + 1):
        for b in range(a + 1, M + 1):
            d[a**3 + b**3].append((a, b))
    q = []
    for v in d.values():
        for i in range(len(v)):
            for j in range(i):
                q.append(tuple(sorted(v[i] + v[j])))
    return sorted(q, key=lambda t: t[3])

QA = quads(500)

def hits(D, E):
    S = set(D)
    return all(S & set(e) for e in E)

def prune(D, E):
    """Remove redundant vertices from D while preserving all hits."""
    D = set(D)
    changed = True
    while changed:
        changed = False
        for u in sorted(D):
            S = D - {u}
            if all(S & set(e) for e in E):
                D = S; changed = True
                break
    return D

def main():
    if len(sys.argv) > 1:
        D0 = set(json.load(open(sys.argv[1])))
    else:
        D0 = set(json.load(open(os.path.join(ROOT, "results", "witness_D_440_443.json"))))
    assert len(D0) == 89 and hits(D0, [q for q in QA if q[3] <= 443])
    D = set(D0)
    out = {}
    report = []
    for N in range(444, 501):
        E = [q for q in QA if q[3] <= N]
        while True:
            unhit = [e for e in E if not (D & set(e))]
            if not unhit:
                break
            # greedy vertex covering most currently unhit edges
            cnt = collections.Counter()
            for e in unhit:
                for v in e:
                    cnt[v] += 1
            v = max(cnt.items(), key=lambda kv: (kv[1], -kv[0]))[0]
            D.add(v)
        D = prune(D, E)
        assert hits(D, E)
        A = [v for v in range(1, N + 1) if v not in D]
        out[str(N)] = {"lower_bound": len(A), "witness_A": A}
        report.append((N, len(D), len(A)))
        print(N, "Dsize", len(D), "A size", len(A), flush=True)
    os.makedirs(os.path.join(ROOT, "results"), exist_ok=True)
    with open(os.path.join(ROOT, "results", "lower_bounds_444_500.json"), "w") as f:
        json.dump(out, f, separators=(",", ":"))
    print("wrote results/lower_bounds_444_500.json")

if __name__ == "__main__":
    main()
