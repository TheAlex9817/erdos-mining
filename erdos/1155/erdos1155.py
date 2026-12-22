#!/usr/bin/env python3
"""Erdos #1155, Part 1 -- exact expected terminal edge counts for the uniform
triangle removal process on complete graphs.

Process (erdosproblems.com/1155): start from G = K_n.  While G contains a
triangle, choose one triangle uniformly at random among all triangles of G and
delete its three edges.  The process stops when G is triangle-free; f(n) is the
number of edges of the terminal graph.  This program computes E[f(n)] exactly
for small n:

    E[f(4)] = 3
    E[f(5)] = 4
    E[f(6)] = 18/5
    E[f(7)] = 8637/2002
    E[f(8)] = 20624749/3203200

Two independent exact methods are implemented and cross-checked:

  A. labeled-state DP: memoized recursion over reachable edge subsets of K_n,
     E[G] = |E(G)| if G is triangle-free, otherwise the average of E[G - T]
     over the triangles T of G.

  B. isomorphism-class DP: the same recursion quotiented by graph
     isomorphism, over all graphs on n vertices up to isomorphism (11, 34,
     156, 1044, 12346 classes for n = 4..8).  The canonical form is exact: the
     lexicographically smallest adjacency bitmask over all n! vertex
     orderings, found by depth-first search with safe lexicographic pruning.

  C. forward probability DP: propagate the distribution of the process level
     by level with a common integer denominator per level (lcm of the triangle
     counts), an independent direction and arithmetic.

A Monte Carlo simulation gives a fourth, approximate check.

Usage:
    python3 erdos1155.py                  # exact table + terminal distributions
    python3 erdos1155.py --selftest       # analytic cases, cross-method, Monte Carlo
    python3 erdos1155.py --max-n 7        # limit the orbit-DP range
"""

import argparse
import itertools
import random
import time
from collections import defaultdict
from fractions import Fraction


def build_graph_tables(n):
    """Edge list and triangle edge-masks of K_n; edges are indexed by position."""
    edges = [(u, v) for u in range(n) for v in range(u + 1, n)]
    index = {e: k for k, e in enumerate(edges)}
    triangles = []
    for a, b, c in itertools.combinations(range(n), 3):
        triangles.append(
            (1 << index[(a, b)]) | (1 << index[(a, c)]) | (1 << index[(b, c)])
        )
    return edges, triangles


# --------------------------------------------------------------------------
# Method A: exact DP on labeled states
# --------------------------------------------------------------------------

def exact_labeled(n, want_distribution=False):
    """Exact E[f(n)] by memoized recursion over reachable labeled states.

    Returns (value, number_of_states) or (value, states, distribution).
    """
    edges, triangles = build_graph_tables(n)
    full = (1 << len(edges)) - 1
    memo = {}

    def value(g):
        if g in memo:
            return memo[g]
        present = [t for t in triangles if g & t == t]
        if not present:  # terminal, triangle-free
            result = Fraction(g.bit_count())
        else:
            result = sum((value(g ^ t) for t in present), Fraction(0)) / len(present)
        memo[g] = result
        return result

    result = value(full)
    if not want_distribution:
        return result, len(memo)
    if n > 7:
        # enumerating every removal path is only affordable for n <= 7
        return result, len(memo), None

    dist = defaultdict(Fraction)

    def walk(g, p):
        present = [t for t in triangles if g & t == t]
        if not present:
            dist[g.bit_count()] += p
        else:
            q = p / len(present)
            for t in present:
                walk(g ^ t, q)

    walk(full, Fraction(1))
    return result, len(memo), dict(sorted(dist.items()))


# --------------------------------------------------------------------------
# Method B: exact DP on isomorphism classes
# --------------------------------------------------------------------------

class CanonicalLabeler:
    """Exact canonical form of a graph on n labeled vertices.

    The canonical form is the lexicographically smallest adjacency bitmask
    over all n! vertex orderings (rows compared from position 0 upwards, each
    row read as a bitmask).  A depth-first search over orderings prunes a
    branch as soon as its partial matrix is lexicographically greater than the
    best complete matrix found so far; no branch that could contain the
    minimum is ever discarded.
    """

    def __init__(self, n, edges):
        self.n = n
        self.edges = edges
        self.index = {e: k for k, e in enumerate(edges)}
        self.full = (1 << len(edges)) - 1
        self.memo = {}

    def _adjacency(self, mask):
        adj = [0] * self.n
        for k, (u, v) in enumerate(self.edges):
            if mask >> k & 1:
                adj[u] |= 1 << v
                adj[v] |= 1 << u
        return adj

    def _mask_in_order(self, adj, order):
        m = 0
        for i, v in enumerate(order):
            for j in range(i):
                if adj[v] >> order[j] & 1:
                    m |= 1 << self.index[(j, i)]
        return m

    @staticmethod
    def _refine(adj):
        """Stable color refinement (1-WL); the colors are isomorphism invariants."""
        n = len(adj)
        color = [row.bit_count() for row in adj]
        while True:
            sig = [
                (color[v], tuple(sorted(color[u] for u in range(n) if adj[v] >> u & 1)))
                for v in range(n)
            ]
            keys = {s: i for i, s in enumerate(sorted(set(sig)))}
            new = [keys[s] for s in sig]
            if len(set(new)) == len(set(color)):
                return new
            color = new

    def canon(self, mask):
        if mask in self.memo:
            return self.memo[mask]
        n = self.n
        if mask == 0 or mask == self.full:
            self.memo[mask] = mask
            return mask
        adj = self._adjacency(mask)
        # heuristic initial bound: order by refinement color
        color = self._refine(adj)
        order0 = sorted(range(n), key=lambda v: (color[v], v))
        best = [self._mask_in_order(adj, order0)]
        best_order = order0

        placed = []

        def row_of(v, order):
            r = 0
            for j, u in enumerate(order):
                if adj[v] >> u & 1:
                    r |= 1 << j
            return r

        def prune(k, rows):
            # optimistic completion: known rows 0..k-1, all later rows zero.
            # Compare with the best complete matrix from the most significant
            # row (n-1) down; prune only if the optimistic matrix cannot beat it.
            for i in range(n - 1, -1, -1):
                b = row_of(best_order[i], best_order[:i])
                o = rows[i] if i < k else 0
                if o > b:
                    return True
                if o < b:
                    return False
            return True  # equal: no strictly better completion exists

        def dfs(k, rows):
            if k == n:
                m = self._mask_in_order(adj, placed)
                if m < best[0]:
                    best[0] = m
                    best_order[:] = list(placed)
                return
            if prune(k, rows):
                return
            used = set(placed)
            candidates = [v for v in range(n) if v not in used]
            candidates.sort(key=lambda v: (row_of(v, placed), v))
            for v in candidates:
                r = row_of(v, placed)
                placed.append(v)
                dfs(k + 1, rows + [r])
                placed.pop()

        dfs(0, [])
        self.memo[mask] = best[0]
        return best[0]


def graph_classes(n):
    """All graphs on n vertices up to isomorphism, one representative each."""
    edges, _ = build_graph_tables(n)
    labeler = CanonicalLabeler(n, edges)
    start = 0
    seen = {labeler.canon(start)}
    frontier = [start]
    reps = [start]
    while frontier:
        nxt = []
        for g in frontier:
            for k in range(len(edges)):
                h = g | (1 << k)
                c = labeler.canon(h)
                if c not in seen:
                    seen.add(c)
                    reps.append(h)
                    nxt.append(h)
        frontier = nxt
    return labeler, reps


def exact_orbit(n):
    """Exact E[f(n)] by DP over isomorphism classes.

    For a class with representative G, the triangles of G split into classes;
    E is the average of E(G - T) over all triangles T, computed exactly with
    Fractions.  Returns (value, number_of_classes).
    """
    labeler, reps = graph_classes(n)
    edges, triangles = build_graph_tables(n)
    by_edges = sorted(reps, key=lambda g: g.bit_count())
    val = {}
    for g in by_edges:
        cg = labeler.canon(g)
        present = [t for t in triangles if g & t == t]
        if not present:
            val[cg] = Fraction(g.bit_count())
        else:
            acc = Fraction(0)
            for t in present:
                acc += val[labeler.canon(g ^ t)]
            val[cg] = acc / len(present)
    full = (1 << len(edges)) - 1
    return val[labeler.canon(full)], len(reps)


# --------------------------------------------------------------------------
# Method C: exact forward probability DP with integer common denominators
# --------------------------------------------------------------------------

def exact_forward(n, want_distribution=False):
    """Exact E[f(n)] by propagating state probabilities forward.

    States with the same number of remaining edges form a level.  At each
    level the transition probabilities are 1/t(G) (t = number of triangles),
    so scaling every numerator of a level by L = lcm of the t(G) of that level
    keeps all arithmetic in integers: pi(G) = a(G)/D with D = product of the
    level L's.  This is independent of the backward recursion in method A:
    different direction, different arithmetic.

    Returns (value, number_of_states) or (value, states, distribution).
    """
    from math import lcm

    edges, triangles = build_graph_tables(n)
    full = (1 << len(edges)) - 1
    level = {full: 1}
    denom = 1
    terminal = defaultdict(int)
    seen = 1
    while level:
        tcount = {g: sum(1 for t in triangles if g & t == t) for g in level}
        nonterminal = [g for g, t in tcount.items() if t]
        for g, a in level.items():
            if tcount[g] == 0:
                terminal[g] += a
        if not nonterminal:
            break
        L = 1
        for g in nonterminal:
            L = lcm(L, tcount[g])
        nxt = defaultdict(int)
        for g in nonterminal:
            a = level[g] * (L // tcount[g])
            for t in triangles:
                if g & t == t:
                    nxt[g ^ t] += a
        # terminals do not move, but their denominator grows with the level
        for g in terminal:
            terminal[g] *= L
        denom *= L
        level = dict(nxt)
        seen += len(level)

    total = sum(a * g.bit_count() for g, a in terminal.items())
    value = Fraction(total, denom)
    if not want_distribution:
        return value, seen
    dist = defaultdict(Fraction)
    for g, a in terminal.items():
        dist[g.bit_count()] += Fraction(a, denom)
    return value, seen, dict(sorted(dist.items()))



# --------------------------------------------------------------------------
# Monte Carlo check (approximate)
# --------------------------------------------------------------------------

def monte_carlo(n, trials, seed=1155):
    """Simulated mean of f(n) with its standard error."""
    rng = random.Random(seed)
    edges, triangles = build_graph_tables(n)
    s1 = s2 = 0
    for _ in range(trials):
        g = (1 << len(edges)) - 1
        while True:
            present = [t for t in triangles if g & t == t]
            if not present:
                break
            g ^= rng.choice(present)
        x = g.bit_count()
        s1 += x
        s2 += x * x
    mean = s1 / trials
    var = s2 / trials - mean * mean
    return mean, (max(var, 0.0) / trials) ** 0.5


# --------------------------------------------------------------------------
# Driver
# --------------------------------------------------------------------------

def selftest():
    ok = True

    # 1. Analytic cases: from K_4 any triangle removal leaves a 3-edge star,
    #    and from K_5 the process always ends with a 4-cycle.
    for n, expected in ((4, Fraction(3)), (5, Fraction(4))):
        got, _ = exact_labeled(n)
        status = "ok" if got == expected else "FAIL"
        ok &= got == expected
        print(f"analytic  n={n}: E[f(n)] = {got} (expected {expected}) {status}")

    # 2. Cross-method agreement: backward labeled vs forward integer DP, n = 4..8
    for n in range(4, 9):
        a, states = exact_labeled(n)
        c, fstates = exact_forward(n)
        status = "ok" if a == c else "FAIL"
        ok &= a == c
        print(f"cross     n={n}: backward {a} ({states} states) vs forward {c} ({fstates} states) {status}")

    # 3. Orbit DP (exact canonical labeling over isomorphism classes), n = 4..6
    for n in range(4, 7):
        a, _ = exact_labeled(n)
        b, classes = exact_orbit(n)
        status = "ok" if a == b else "FAIL"
        ok &= a == b
        print(f"orbit     n={n}: labeled {a} vs orbit {b} ({classes} classes) {status}")

    # 4. Terminal distributions agree where both exact methods are affordable
    for n in range(4, 8):
        _, _, da = exact_labeled(n, want_distribution=True)
        _, _, dc = exact_forward(n, want_distribution=True)
        status = "ok" if da == dc else "FAIL"
        ok &= da == dc
        print(f"dist      n={n}: backward vs forward terminal distribution {status}")

    # 5. Monte Carlo agreement (5 sigma), n = 6..8
    for n, trials in ((6, 20000), (7, 20000), (8, 20000)):
        exact, _ = exact_labeled(n)
        mean, se = monte_carlo(n, trials)
        within = abs(float(exact) - mean) <= 5 * se + 1e-12
        ok &= within
        print(
            f"monte     n={n}: exact {exact} = {float(exact):.4f}, "
            f"simulation {mean:.4f} +- {se:.4f} ({trials} trials) {'ok' if within else 'FAIL'}"
        )

    print("SELFTEST", "PASSED" if ok else "FAILED")
    return ok


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--max-n", type=int, default=8, help="largest n for the exact table (default 8)")
    ap.add_argument("--selftest", action="store_true", help="run analytic, cross-method and Monte Carlo checks")
    args = ap.parse_args()

    if args.selftest:
        raise SystemExit(0 if selftest() else 1)

    print("Erdos #1155 Part 1 -- exact E[f(n)], uniform triangle removal on K_n")
    print("n  E[f(n)] (exact)         decimal     states  terminal distribution")
    t0 = time.time()
    for n in range(4, args.max_n + 1):
        val, states, dist = exact_labeled(n, want_distribution=True)
        dist_txt = "n/a (path enumeration too large)" if dist is None else ", ".join(
            f"P[f={e}] = {p}" for e, p in dist.items()
        )
        print(f"{n}  {str(val):21s} {float(val):9.6f}  {states:6d}  {dist_txt}")
    print(f"total time {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
