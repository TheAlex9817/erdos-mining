#!/usr/bin/env python3
"""Circulant (Z_n-invariant) balanced r-colourings of K_n.

A circulant colouring gives every edge the colour of its cyclic distance
d = min(|i-j|, n-|i-j|) in 1..floor(n/2), so it is invariant under the cyclic
group Z_n.  This is a strict sub-family of all colourings: UNSAT here only
rules out Z_n-invariant balanced colourings, never all of them.  SAT here
(with the colouring checked by balance.py) is a genuine balanced colouring.

Usage: circulant.py N R OUT.cnf
"""
import itertools
import sys


def gen(n, r, out):
    half = n // 2
    # var(d,c) = (d-1)*r + c + 1
    def var(d, c):
        return (d - 1) * r + c + 1

    clauses = []
    for d in range(1, half + 1):
        clauses.append([var(d, c) for c in range(r)])
        for c in range(r):
            for c2 in range(c + 1, r):
                clauses.append([-var(d, c), -var(d, c2)])
    # translations act transitively, so it suffices to check (r+1)-sets containing 0
    for rest in itertools.combinations(range(1, n), r):
        S = (0,) + rest
        dists = set()
        for a, b in itertools.combinations(S, 2):
            d = abs(a - b)
            dists.add(min(d, n - d))
        for c in range(r):
            clauses.append([var(d, c) for d in sorted(dists)])
    with open(out, "w") as f:
        f.write("c circulant balanced %d-colouring of K_%d\n" % (r, n))
        f.write("p cnf %d %d\n" % (half * r, len(clauses)))
        for cl in clauses:
            f.write(" ".join(map(str, cl)) + " 0\n")
    return half * r, len(clauses)


def read_circulant_model(path, n, r):
    half = n // 2
    vals = {}
    for line in open(path):
        if line.startswith("v"):
            for tok in line.split()[1:]:
                lit = int(tok)
                if lit:
                    vals[abs(lit)] = lit > 0
    dist_colour = {}
    for d in range(1, half + 1):
        cs = [c for c in range(r) if vals.get((d - 1) * r + c + 1, False)]
        if len(cs) != 1:
            raise SystemExit("distance %d has %d colours" % (d, len(cs)))
        dist_colour[d] = cs[0]
    return dist_colour


def expand(n, dist_colour):
    edges = [(i, j) for i in range(n) for j in range(i + 1, n)]
    colours = []
    for (i, j) in edges:
        d = abs(i - j)
        colours.append(dist_colour[min(d, n - d)])
    return colours


if __name__ == "__main__":
    if len(sys.argv) >= 5 and sys.argv[1] == "read-model":
        n, r = int(sys.argv[2]), int(sys.argv[3])
        dc = read_circulant_model(sys.argv[4], n, r)
        print(" ".join("d%d=%d" % (d, dc[d]) for d in sorted(dc)))
        colours = expand(n, dc)
        sys.path.insert(0, __file__.rsplit("/", 1)[0])
        from balance import check_colouring, save_colouring
        save_colouring(sys.argv[5], n, r, colours)
        ok, msg = check_colouring(n, r, colours)
        print(("PASS" if ok else "FAIL") + ": " + msg)
        sys.exit(0 if ok else 1)
    n, r, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    v, c = gen(n, r, out)
    print("wrote %s: %d vars, %d clauses" % (out, v, c))
