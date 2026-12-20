#!/usr/bin/env python3
"""Erdos #132 mining: exact search for n-point planar sets with few 'rare' distances.

A distance d is rare for a set A of n points when 1 <= m_A(d) <= n
(occurs at least once, between at most n pairs).

Question (#132): must there always be at least two rare distances?

All arithmetic is exact: integer coordinates give integer squared distances,
and squared distance is injective on distances.
"""
from collections import Counter
from itertools import combinations
import sys


def profile(points):
    c = Counter()
    n = len(points)
    for i in range(n):
        xi, yi = points[i]
        for j in range(i + 1, n):
            dx = xi - points[j][0]
            dy = yi - points[j][1]
            c[dx * dx + dy * dy] += 1
    return c


def rare_count(points):
    n = len(points)
    return sum(1 for m in profile(points).values() if m <= n)


def canonical(points):
    """Translation + vertical-reflection canonical form (for dedupe only)."""
    mx = min(p[0] for p in points)
    my = min(p[1] for p in points)
    t = sorted((x - mx, y - my) for x, y in points)
    w = max(x for x, _ in t)
    t2 = sorted((w - x, y) for x, y in t)
    return tuple(min(t, t2))


def kmax(n):
    """Max number of distinct distances a counterexample (<=1 rare) may have."""
    T = n * (n - 1) // 2
    # exactly one rare class (the diameter, always <= n), all others >= n+1
    return (T - 1) // (n + 1) + 1


def feasible_extension(counts, remaining_pairs, n, target_rare=1):
    """Can the current multiplicity classes extend to exactly `target_rare` rare ones?

    counts: list of current class multiplicities; remaining_pairs: pairs not yet formed.
    Necessary-condition prune (sound): returns False only if provably impossible.
    """
    if not counts:
        return True
    stuck = [m for m in counts if m + remaining_pairs <= n]  # can never exceed n
    if len(stuck) > target_rare:
        return False
    if len(stuck) == target_rare:
        # every other class must be pushed above n
        need = sum(max(0, n + 1 - m) for m in counts if m + remaining_pairs > n)
        return need <= remaining_pairs
    # no class is stuck yet: choose which class stays rare (cheapest to leave)
    best = min(
        sum(max(0, n + 1 - m2) for j, m2 in enumerate(counts) if j != i and m2 <= n)
        for i in range(len(counts))
    )
    return best <= remaining_pairs


def search_counterexample(n, g, limit=1):
    """Exhaustive DFS over point sets in [0,g]^2 looking for <=1 rare distance.

    Returns list of witnesses (up to translation canonical form).
    Sound within the integer grid: prunes never discard a potential witness.
    """
    grid = [(x, y) for x in range(g + 1) for y in range(g + 1)]
    if len(grid) < n:
        return []
    K = kmax(n)
    found = []
    pts = []
    counts = Counter()  # squared distance -> multiplicity
    total_pairs = n * (n - 1) // 2

    def dfs(start, remaining):
        nonlocal found
        if len(found) >= limit:
            return
        if remaining == 0:
            rare = sum(1 for m in counts.values() if m <= n)
            if rare <= 1:
                c = canonical(pts)
                if c not in found:
                    found.append(c)
            return
        for idx in range(start, len(grid)):
            p = grid[idx]
            # points are in lexicographic order (enforced by idx > start);
            # translation copies are removed by canonicalizing witnesses at the end
            added = []
            ok = True
            x, y = p
            for q in pts:
                d = (x - q[0]) ** 2 + (y - q[1]) ** 2
                counts[d] += 1
                added.append(d)
            # prune 1: distinct distance budget
            if len(counts) > K:
                ok = False
            else:
                formed = len(pts) + 1
                remaining_pairs = total_pairs - formed * (formed - 1) // 2
                # prune 2: profile feasibility
                if not feasible_extension(list(counts.values()), remaining_pairs, n):
                    ok = False
            if ok:
                pts.append(p)
                dfs(idx + 1, remaining - 1)
                pts.pop()
            for d in added:
                counts[d] -= 1
                if counts[d] == 0:
                    del counts[d]
            if len(found) >= limit:
                return

    dfs(0, n)
    return found


def best_in_grid(n, g):
    """Minimum rare count over all n-subsets of [0,g]^2 (exact), plus an example."""
    grid = [(x, y) for x in range(g + 1) for y in range(g + 1)]
    best = None
    witness = None
    counts = Counter()
    pts = []

    def dfs(start, remaining):
        nonlocal best, witness
        if remaining == 0:
            rare = sum(1 for m in counts.values() if m <= n)
            if best is None or rare < best:
                best = rare
                witness = canonical(pts)
            return
        for idx in range(start, len(grid)):
            p = grid[idx]
            x, y = p
            added = []
            for q in pts:
                d = (x - q[0]) ** 2 + (y - q[1]) ** 2
                counts[d] += 1
                added.append(d)
            # valid prune: a class that cannot exceed n even receiving every
            # remaining pair is definitely rare, so it lower-bounds the final count
            k = len(pts) + 1
            remaining_pairs = n * (n - 1) // 2 - k * (k - 1) // 2
            stuck = sum(1 for m in counts.values() if m + remaining_pairs <= n)
            if best is None or stuck < best:
                pts.append(p)
                dfs(idx + 1, remaining - 1)
                pts.pop()
            for d in added:
                counts[d] -= 1
                if counts[d] == 0:
                    del counts[d]

    dfs(0, n)
    return best, witness


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "ce"
    if mode == "ce":
        for n in range(4, int(sys.argv[2]) + 1 if len(sys.argv) > 2 else 13):
            g = int(sys.argv[3]) if len(sys.argv) > 3 else 4
            if (g + 1) ** 2 < n:
                continue
            w = search_counterexample(n, g, limit=3)
            print(f"n={n} g={g} kmax={kmax(n)} counterexamples<=1 rare: {len(w)}")
            for t in w:
                print("   ", t, "profile", dict(sorted(profile(t).items())))
            sys.stdout.flush()
    elif mode == "best":
        for n in range(5, int(sys.argv[2]) + 1 if len(sys.argv) > 2 else 10):
            g = int(sys.argv[3]) if len(sys.argv) > 3 else 4
            if (g + 1) ** 2 < n:
                continue
            b, w = best_in_grid(n, g)
            print(f"n={n} g={g} min rare = {b} witness={w} profile={dict(sorted(profile(w).items())) if w else None}")
            sys.stdout.flush()
