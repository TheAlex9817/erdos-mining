#!/usr/bin/env python3
"""Exhaustive exact enumeration of convex lattice point sets.

For every n-subset of the (g+1)x(g+1) integer grid that is in convex position
(every point a strict vertex of its hull) we compute the exact multiplicity
profile and record (k, R, N).  A subset of a convex set is convex, so the DFS
prunes as soon as the current set leaves convex position; this is sound and
complete for the grid.

All arithmetic is integer arithmetic.

Run:  python3 scripts/enumerate_convex.py [nmax] [gmax]
"""
import sys
from collections import Counter

from lib132 import classify, convex_position


def enumerate_n(n, g):
    grid = [(x, y) for x in range(g + 1) for y in range(g + 1)]
    G = len(grid)
    sq = [[(grid[i][0] - grid[j][0]) ** 2 + (grid[i][1] - grid[j][1]) ** 2
           for j in range(G)] for i in range(G)]
    stats = Counter()
    best = {"R": None, "worst": [], "N": -1, "Nex": [], "kmin": None, "kmax": None}
    sel = []
    prof = Counter()

    def dfs(start, remaining):
        if remaining == 0:
            k, R, N = classify(prof, n)
            stats[(k, R, N)] += 1
            if best["R"] is None or R < best["R"]:
                best["R"] = R
                best["worst"] = []
            if R == best["R"]:
                best["worst"].append((tuple(sorted(prof.values(), reverse=True)),
                                      tuple(grid[i] for i in sel)))
            if N > best["N"]:
                best["N"] = N
                best["Nex"] = []
            if N == best["N"]:
                best["Nex"].append((tuple(sorted(prof.values(), reverse=True)),
                                    tuple(grid[i] for i in sel)))
            if best["kmin"] is None or k < best["kmin"]:
                best["kmin"] = k
            if best["kmax"] is None or k > best["kmax"]:
                best["kmax"] = k
            return
        for idx in range(start, G):
            pts = [grid[i] for i in sel] + [grid[idx]]
            if len(pts) > 1 and not convex_position(pts):
                continue
            added = []
            for i in sel:
                d = sq[i][idx]
                prof[d] += 1
                added.append(d)
            sel.append(idx)
            dfs(idx + 1, remaining - 1)
            sel.pop()
            for d in added:
                prof[d] -= 1
                if prof[d] == 0:
                    del prof[d]

    dfs(0, n)
    return stats, best


def r_distribution(stats):
    out = Counter()
    for (k, R, N), cnt in stats.items():
        out[R] += cnt
    return dict(sorted(out.items()))


def main(nmax=8, gmax=5):
    rows = []
    for g in range(3, gmax + 1):
        for n in range(4, min(nmax, (g + 1) ** 2) + 1):
            stats, best = enumerate_n(n, g)
            total = sum(stats.values())
            if total == 0:
                continue
            rows.append((n, g, total, best["R"], best["N"], best["kmin"], best["kmax"]))
            print(f"n={n:>2} g={g}: convex sets={total:>7}  k in [{best['kmin']},{best['kmax']}]"
                  f"  min R={best['R']}  max N={best['N']}")
            print(f"        R distribution: {r_distribution(stats)}")
            print(f"        min-R example profile: {best['worst'][0][0]}")
            print(f"        max-N example profile: {best['Nex'][0][0]}")
            sys.stdout.flush()
    return rows


if __name__ == "__main__":
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 8
    gmax = int(sys.argv[2]) if len(sys.argv) > 2 else 5
    main(nmax, gmax)
