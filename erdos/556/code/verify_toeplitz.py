#!/usr/bin/env python3
"""Independent re-derivation of the Toeplitz conclusions for n = 9.

The C program bin/toeplitz decides, for every difference set S of
{1..floor(N/2)}, whether the circulant graph on Z_N with differences +-S
contains a C_9.  This script re-derives the same conclusions in Python
with a separate exhaustive DFS and the monotonicity argument:

  * every set of size <= 4 is decided exactly by the Python DFS
    (exhaustive when C_9-free, early exit when not);
  * a set of size >= 5 contains a 4-subset, so if all 4-subsets contain
    C_9 then every larger set does (monotonicity);
  * the number of Toeplitz colourings avoiding a monochromatic C_9 is then
    counted combinatorially from the verified free family.

It also verifies the N=32 witness colouring structurally.

For N=33, n=9 the C program reports: 47 free difference sets, maximal ones
of size <= 3, and 0 good colourings.  This script re-checks each link.
"""

import itertools
import sys

N = 33
n = 9


def build_adj(N, diffs):
    adj = [set() for _ in range(N)]
    for d in diffs:
        assert 1 <= d <= N // 2
        for x in range(N):
            y = (x + d) % N
            adj[x].add(y)
            adj[y].add(x)
    return [sorted(a) for a in adj]


def bipartite(adj):
    col = [-1] * len(adj)
    for s in range(len(adj)):
        if col[s] >= 0:
            continue
        col[s] = 0
        stack = [s]
        while stack:
            v = stack.pop()
            for w in adj[v]:
                if col[w] < 0:
                    col[w] = 1 - col[v]
                    stack.append(w)
                elif col[w] == col[v]:
                    return False
    return True


def has_c9(N, diffs, log=None):
    """Exhaustive DFS for a simple 9-cycle through 0.  Returns a witness
    list of vertices or None.  The graph is vertex transitive, so a cycle
    exists iff one through 0 exists; reflection x -> -x lets the first
    step be taken positive."""
    adj = build_adj(N, diffs)
    if n % 2 == 1 and bipartite(adj):
        if log is not None:
            log["bipartite"] = True
        return None
    visited = [1]
    path = [0]
    nodes = [0]

    def rec(pos, depth):
        nodes[0] += 1
        if depth == n - 1:
            return 0 in adj[pos]
        for y in adj[pos]:
            bit = 1 << y
            if visited[0] & bit:
                continue
            if depth == 0 and y > N // 2:
                continue  # reflection symmetry break
            path.append(y)
            visited[0] |= bit
            if rec(y, depth + 1):
                return True
            visited[0] &= ~bit
            path.pop()
        return False

    found = rec(0, 0)
    if log is not None:
        log["nodes"] = nodes[0]
    return list(path) if found else None


def check_witness(N, diffs, cyc):
    """A returned cycle must be simple and its edges must be differences."""
    assert len(cyc) == n and len(set(cyc)) == n
    S = set(diffs)
    for i in range(n):
        a, b = cyc[i], cyc[(i + 1) % n]
        d = (b - a) % N
        assert min(d, N - d) in S, (a, b, d)


def main():
    print("=== N=33 n=9 independent re-derivation")
    all_diffs = list(range(1, N // 2 + 1))
    free = set()
    decided = 0
    total_nodes = 0
    # sizes 0..3: exact verdicts
    for size in range(0, 4):
        for S in itertools.combinations(all_diffs, size):
            log = {}
            w = has_c9(N, S, log)
            total_nodes += log.get("nodes", 0)
            if w is not None:
                check_witness(N, S, w)
            else:
                free.add(frozenset(S))
            decided += 1
    print("sets of size <= 3 decided: %d (nodes %d), free: %d"
          % (decided, total_nodes, len(free)))
    maximal = [s for s in free if not any(s < t for t in free)]
    print("maximal free sets (%d):" % len(maximal),
          sorted(sorted(s) for s in maximal))

    # size 4: every 4-set must contain C_9 (else a larger maximal free set)
    four_free = 0
    four_nodes = 0
    for S in itertools.combinations(all_diffs, 4):
        log = {}
        w = has_c9(N, S, log)
        four_nodes += log.get("nodes", 0)
        if w is None:
            four_free += 1
        else:
            check_witness(N, S, w)
    print("4-sets checked: %d, C_9-free among them: %d (nodes %d)"
          % (1820, four_free, four_nodes))
    assert four_free == 0, "a 4-set is C_9-free: free family is larger"
    print("=> every set of size >= 4 contains C_9 (monotonicity)")

    # combinatorial count of good Toeplitz colourings from the free family
    good = 0
    for S0 in free:
        for S1 in free:
            if S0 & S1:
                continue
            S2 = frozenset(all_diffs) - S0 - S1
            if S2 in free:
                good += 1
    print("Toeplitz colourings of K_33 avoiding mono C_9 (from the verified "
          "free family): %d" % good)
    assert good == 0

    print("=== N=32 n=9 witness colouring, structural check")
    witness = [{4, 8, 12, 16}, {1, 3, 5, 7, 9, 11, 13, 15}, {2, 6, 10, 14}]
    for cls in witness:
        adj = build_adj(32, cls)
        # components and bipartiteness
        comp = [-1] * 32
        sizes = []
        for s in range(32):
            if comp[s] >= 0:
                continue
            comp[s] = len(sizes)
            stack = [s]
            size = 0
            while stack:
                v = stack.pop()
                size += 1
                for w in adj[v]:
                    if comp[w] < 0:
                        comp[w] = len(sizes)
                        stack.append(w)
            sizes.append(size)
        print("  class %-24s components=%s bipartite=%s"
              % (sorted(cls), sorted(sizes), bipartite(adj)))
        assert max(sizes) < 9 or bipartite(adj)
    print("=> each class is either small-component or bipartite; with n=9 "
          "odd neither contains C_9")


if __name__ == "__main__":
    main()
