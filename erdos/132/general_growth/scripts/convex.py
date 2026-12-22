#!/usr/bin/env python3
"""Exhaustive and adversarial exact checks of W in convex position.

Part A (exhaustive) [EXACT]: every convex n-subset of the 5x5 grid, n = 4..10,
is enumerated by a complete DFS (a subset of a convex set is convex and a
superset of a non-convex set is non-convex, so pruning on convexity is sound
and complete) and its exact profile is checked: min R, max N,
max(N - max(s,0)) and the number of W violations.
Part B (adversarial) [EXACT]: random convex lattice polygons plus a hill climb
on N - max(s,0) hunt for a W violation; the best value found is reported.

Run: python3 scripts/convex.py [nmax] [gmax] [samples] [seed]
"""
import sys
from collections import Counter

from exactlib import classify, convex_position, hull, sq_profile


def enumerate_convex(n, g):
    grid = [(x, y) for x in range(g + 1) for y in range(g + 1)]
    G = len(grid)
    sq = [[(grid[i][0] - grid[j][0]) ** 2 + (grid[i][1] - grid[j][1]) ** 2
           for j in range(G)] for i in range(G)]
    agg = dict(count=0, minR=None, maxN=-1, maxviol=-10 ** 9, best=None, viol=0)
    sel = []
    prof = Counter()

    def dfs(start, remaining):
        if remaining == 0:
            k = len(prof)
            R = sum(1 for m in prof.values() if m <= n)
            N = k - R
            s = k - n // 2
            viol = N - max(s, 0)
            agg["count"] += 1
            if viol > 0:
                agg["viol"] += 1
            if agg["minR"] is None or R < agg["minR"]:
                agg["minR"] = R
            if N > agg["maxN"]:
                agg["maxN"] = N
            if viol > agg["maxviol"]:
                agg["maxviol"] = viol
                agg["best"] = (tuple(sorted(prof.values(), reverse=True)),
                               tuple(grid[i] for i in sel), k, R, N, s)
            return
        for idx in range(start, G):
            pts = [grid[i] for i in sel] + [grid[idx]]
            if len(pts) > 2 and not convex_position(pts):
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
    return agg


class Rng:
    def __init__(self, seed):
        self.x = seed & 0x7FFFFFFF

    def next(self):
        self.x = (1103515245 * self.x + 12345) & 0x7FFFFFFF
        return self.x

    def randint(self, a, b):
        return a + self.next() % (b - a + 1)


def violation(points):
    n = len(points)
    prof = sq_profile(points)
    k, R, N = classify(prof, n)
    s = k - n // 2
    return N - max(s, 0), n, k, R, N, s


def random_polygon(rng, B, extra=12):
    return hull([(rng.randint(0, B), rng.randint(0, B)) for _ in range(extra)])


def hill_climb(rng, B, steps=400):
    poly = random_polygon(rng, B)
    if len(poly) < 5:
        return None
    cur = poly
    best = violation(cur)
    for _ in range(steps):
        i = rng.randint(0, len(cur) - 1)
        cand = cur[:i] + cur[i + 1:] + [(rng.randint(0, B), rng.randint(0, B))]
        h = hull(cand)
        if len(h) < 5:
            continue
        v = violation(h)
        if v[0] >= best[0]:
            best = v
            cur = h
    return best


def main():
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    gmax = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    samples = int(sys.argv[3]) if len(sys.argv) > 3 else 3000
    seed = int(sys.argv[4]) if len(sys.argv) > 4 else 132
    print("Part A: all convex subsets of the %dx%d grid" % (gmax + 1, gmax + 1))
    for n in range(4, nmax + 1):
        agg = enumerate_convex(n, gmax)
        if agg["count"] == 0:
            print("  n=%2d: no convex subset" % n)
            continue
        print("  n=%2d convex=%7d  minR=%2d  maxN=%2d  max(N-max(s,0))=%2d"
              "  W-violations=%d" % (n, agg["count"], agg["minR"], agg["maxN"],
                                   agg["maxviol"], agg["viol"]))
        if agg["best"]:
            b = agg["best"]
            print("        extremal: profile=%s coords=%s k=%d R=%d N=%d s=%d"
                  % (b[0], b[1], b[2], b[3], b[4], b[5]))
        sys.stdout.flush()
    print("Part B: adversarial random convex lattice polygons (seed %d)" % seed)
    rng = Rng(seed)
    worst = None
    for B in (6, 8, 10, 12):
        for _ in range(samples):
            poly = random_polygon(rng, B)
            if len(poly) < 5:
                continue
            v = violation(poly)
            if worst is None or v[0] > worst[0]:
                worst = v
    print("  random: best N-max(s,0) =", worst[0], " at n,k,R,N,s =", worst[1:])
    worst = None
    for B in (6, 8, 10, 12):
        for _ in range(max(1, samples // 10)):
            v = hill_climb(rng, B)
            if v is not None and (worst is None or v[0] > worst[0]):
                worst = v
    print("  hill climb: best N-max(s,0) =", worst[0], " at n,k,R,N,s =", worst[1:])
    print("  (positive would be a W counterexample; none expected)")


if __name__ == "__main__":
    main()
