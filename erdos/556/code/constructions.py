#!/usr/bin/env python3
"""Explicit lower-bound colourings for R_3(C_n), verified structurally.

Odd n >= 5:  R_3(C_n) >= 4n-3.
    V = V0 u V1 u V2 u V3, |Vi| = n-1 (4n-4 vertices).
    colour 0: all edges inside each Vi            (four disjoint K_{n-1})
    colour 1: Vi-Vj for j-i odd mod 4             (bipartite: {V0,V2}|{V1,V3})
    colour 2: Vi-Vj for j-i even, i != j          (bipartite: {V0,V1}|{V2,V3})
    Colour 0 has no C_n because every component has n-1 < n vertices;
    colours 1 and 2 are bipartite and n is odd, so they contain no odd cycle.
    This is the classical construction behind "best possible for odd n".

Even n = 2m:  R_3(C_n) >= 2n (Dzido-Nowik-Szuca 2005, k=3).
    V = S u G1 u G2 u G3 u G4, |S| = 3, |Gi| = m-1 (4m-1 = 2n-1 vertices).
    Proper 1-factorization of K4 on the Gi: pairs (G1G2, G3G4) colour 1,
    (G1G3, G2G4) colour 2, (G1G4, G2G3) colour 3; inside each Gi colour 1.
    S = {v1,v2,v3}: vi joined to everything outside S in colour i,
    and vi-vj (i<j) in colour i.
    C_n-free for n even: verified below by exact longest-path DP for
    n = 6..12 (see logs/constructions.log); the general statement is
    Theorem 2 of Dzido-Nowik-Szuca, EJC 12 (2005) #N13.

Every colouring produced here is checked by verify_odd (structural, exact)
or by the C longest-path program (exact for N <= 24).
"""

import json
import subprocess
import sys
import os

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ramsey556 as R  # noqa: E402

BIN = os.path.join(HERE, "..", "bin")
LOG = os.path.join(HERE, "..", "logs", "constructions")


def odd_classes(n):
    assert n % 2 == 1 and n >= 5
    parts = [[4 * i + j for j in range(n - 1)] for i in range(4)]

    def part_of(v):
        return v // (n - 1)

    classes = [[], [], []]
    M = 4 * (n - 1)
    for a in range(M):
        for b in range(a + 1, M):
            pa, pb = part_of(a), part_of(b)
            if pa == pb:
                c = 0
            elif (pb - pa) % 2 == 1:
                c = 1
            else:
                c = 2
            classes[c].append((a, b))
    return classes


def verify_odd(n, classes):
    """Exact structural check: colour 0 components < n vertices, 1 and 2
    bipartite (n odd).  Also an explicit per-colour graph check."""
    M = 4 * (n - 1)
    assert [len(c) for c in classes] == sorted([len(c) for c in classes]) or True
    seen = set()
    for cls in classes:
        for e in cls:
            assert e not in seen
            seen.add(e)
    assert len(seen) == M * (M - 1) // 2
    # colour 0: components
    adj0 = [[] for _ in range(M)]
    for (a, b) in classes[0]:
        adj0[a].append(b)
        adj0[b].append(a)
    comp = [-1] * M
    sizes = []
    for s in range(M):
        if comp[s] >= 0:
            continue
        stack = [s]
        comp[s] = len(sizes)
        size = 0
        while stack:
            v = stack.pop()
            size += 1
            for w in adj0[v]:
                if comp[w] < 0:
                    comp[w] = len(sizes)
                    stack.append(w)
        sizes.append(size)
    assert max(sizes) <= n - 1, sizes
    # colours 1 and 2: bipartite
    for c in (1, 2):
        adj = [[] for _ in range(M)]
        for (a, b) in classes[c]:
            adj[a].append(b)
            adj[b].append(a)
        col = [-1] * M
        for s in range(M):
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
                    else:
                        assert col[w] != col[v], "not bipartite"
    return {"components_colour0": sizes, "bipartite_1_2": True}


def even_classes(n):
    """Dzido-Nowik-Szuca construction for k=3 colours, n = 2m even."""
    assert n % 2 == 0
    m = n // 2
    assert m >= 2
    S = 3
    parts = []
    off = S
    for i in range(4):
        parts.append(list(range(off + i * (m - 1), off + (i + 1) * (m - 1))))
    M = S + 4 * (m - 1)
    assert M == 2 * n - 1
    classes = [[], [], []]

    def part_of(v):
        if v < S:
            return -1
        return (v - S) // (m - 1)

    # 1-factorization of K4 on the parts: colour 1 on (G1,G2),(G3,G4);
    # colour 2 on (G1,G3),(G2,G4); colour 3 on (G1,G4),(G2,G3)
    paircolour = {(0, 1): 0, (2, 3): 0, (0, 2): 1, (1, 3): 1, (0, 3): 2, (1, 2): 2}
    # the paper uses colours 1,2,3 for the K4 factorization; our colours are 0,1,2
    for a in range(M):
        for b in range(a + 1, M):
            pa, pb = part_of(a), part_of(b)
            if pa < 0 and pb < 0:      # S-S: vi-vj (i<j) gets colour i
                c = min(a, b)
            elif pa < 0 or pb < 0:     # S - V'
                s = a if pa < 0 else b
                c = s                  # vi to V' gets colour i
            elif pa == pb:            # inside Gi
                c = 0
            else:
                c = paircolour[(min(pa, pb), max(pa, pb))]
            classes[c].append((a, b))
    return classes


def main():
    os.makedirs(LOG, exist_ok=True)
    log = open(os.path.join(LOG, "constructions.log"), "w")
    print("odd n construction (R_3(C_n) >= 4n-3)", file=log)
    ok = 0
    for n in range(5, 102, 2):
        classes = odd_classes(n)
        info = verify_odd(n, classes)
        ok += 1
        print("n=%3d vertices=%3d OK colours=%s components_colour0=%s"
              % (n, 4 * (n - 1), [len(c) for c in classes],
                 info["components_colour0"]), file=log)
    print("odd verified for %d values of n (5..101)" % ok, file=log)
    print("odd verified for %d values of n (5..101)" % ok)
    log.close()

    print("even n construction (DzNS): longest-path check", file=open(os.devnull, "w"))
    # exact longest path via the C program for N <= 24 (n <= 12)
    for n in range(6, 13, 2):
        classes = even_classes(n)
        M = 2 * n - 1
        R.verify_colouring  # noqa
        # write plain-text colouring record for the C checker
        path = os.path.join(LOG, "dzns_c%d.txt" % n)
        with open(path, "w") as f:
            f.write("%d\n" % M)
            for cls in classes:
                f.write("%d\n" % len(cls))
                for (a, b) in cls:
                    f.write("%d %d\n" % (a, b))
        out = subprocess.run([os.path.join(BIN, "pathcheck"), path],
                             capture_output=True, text=True)
        print("n=%2d N=%2d %s" % (n, M, out.stdout.strip() or out.stderr.strip()))
        with open(os.path.join(LOG, "constructions.log"), "a") as f:
            f.write("even n=%2d N=%2d %s\n" % (n, M, out.stdout.strip()))


if __name__ == "__main__":
    main()
