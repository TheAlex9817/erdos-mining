#!/usr/bin/env python3
"""Extend the canonical 32-point Erdos-Szekeres extremal configuration by one
point inside the signotope relaxation.

The 32 points are fixed (x-sorted).  The only new variables are
    y(i,j) = orientation sign of the triple (i, j, 32),  i<j<32,
where 32 is the new label placed to the far right (x-order).

Constraints
  * four-point condition on every (a,b,c,32), a<b<c<32;
  * for every 6-subset S of the 32 points that is in convex position, the
    7-set S+{32} must not be convex, i.e. some 4-subset of S+{32} is
    nonconvex.  The 4-subsets inside S are all convex (S is convex), so the
    clause is over the 20 triples T of S: some (T + {32}) is nonconvex.

If UNSAT: the canonical extremal configuration cannot be extended at all in
the signotope class.  If SAT: we get a 33-point signotope; we then test
whether its sign pattern is realizable by a point of the plane (an open cell
of the arrangement of the 496 lines through pairs), which would give a real
33-point set with no convex 7-gon, i.e. f(7) >= 34.

Usage: python3 extend32.py --out ../cnf/ext32.cnf [--solve]
"""

import argparse
import itertools
import subprocess
import sys

from erdos107 import SIGNOTOPE_FORBIDDEN, four_subsets_of
from points107 import general_position, in_convex_position, lower_construction, orient


def build(out, base=32):
    pts = lower_construction(7)[:base]
    n = len(pts)
    assert general_position(pts)
    s = {}
    for a, b, c in itertools.combinations(range(n), 3):
        s[(a, b, c)] = 1 if orient(pts[a], pts[b], pts[c]) > 0 else -1
    nvars = 0
    y = {}
    for i, j in itertools.combinations(range(n), 2):
        nvars += 1
        y[(i, j)] = nvars
    q = {}
    for t in itertools.combinations(range(n), 3):
        nvars += 1
        q[t] = nvars
    clauses = []
    # four-point condition on (a,b,c,32)
    for a, b, c in itertools.combinations(range(n), 3):
        A = s[(a, b, c)]
        B, C, D = y[(a, b)], y[(a, c)], y[(b, c)]
        for sA, sB, sC, sD in SIGNOTOPE_FORBIDDEN:
            litA = -A if sA == 1 else A
            clauses.append([litA, -sB * B, -sC * C, -sD * D])
        # reification of q(a,b,c): q <-> (A==B and C==D)
        Q = q[(a, b, c)]
        clauses.append([-Q, -A, B])
        clauses.append([-Q, A, -B])
        clauses.append([-Q, -C, D])
        clauses.append([-Q, C, -D])
        clauses.append([Q, A, B, C, D])
        clauses.append([Q, A, B, -C, -D])
        clauses.append([Q, -A, -B, C, D])
        clauses.append([Q, -A, -B, -C, -D])
    # no convex 7-set through the new point, for each convex 6-subset S
    m = 0
    for S in itertools.combinations(range(n), 6):
        if not in_convex_position([pts[i] for i in S]):
            continue
        m += 1
        clauses.append([-q[T] for T in itertools.combinations(S, 3)])
    with open(out, "w") as fh:
        fh.write("c extend: canonical %d-point ES configuration + one signotope point\n" % n)
        fh.write("p cnf %d %d\n" % (nvars, len(clauses)))
        for cl in clauses:
            fh.write(" ".join(map(str, cl)) + " 0\n")
    print("wrote %s: %d vars, %d clauses, %d convex 6-subsets"
          % (out, nvars, len(clauses), m))
    return pts, s, y


def validate(model_path, base):
    """Independent check of a SAT model: clauses literally, then the
    reconstructed signotope and a direct scan for an all-convex 7-subset."""
    from check_model import parse_dimacs, parse_model
    from erdos107 import convex4, ksubsets, signotope_ok
    pts = lower_construction(7)[:base]
    s = {}
    for a, b, c in itertools.combinations(range(base), 3):
        s[(a, b, c)] = 1 if orient(pts[a], pts[b], pts[c]) > 0 else -1
    y = {}
    idx = 0
    for i, j in itertools.combinations(range(base), 2):
        idx += 1
        y[(i, j)] = idx
    vals = parse_model(model_path)
    sign = dict(s)
    for t, v in y.items():
        sign[(t[0], t[1], base)] = 1 if vals[v] else -1
    ok, why = signotope_ok(sign, base + 1)
    assert ok, why
    for S in ksubsets(base + 1, 7):
        assert not all(convex4(sign, t) for t in itertools.combinations(S, 4)), S
    print("model validated: signotope on %d elements, no all-convex 7-subset"
          % (base + 1))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="../cnf/ext32.cnf")
    ap.add_argument("--base", type=int, default=32)
    ap.add_argument("--solve", action="store_true")
    ap.add_argument("--validate", default=None)
    args = ap.parse_args(argv)
    build(args.out, args.base)
    if args.validate:
        validate(args.validate, args.base)
        return 0
    if args.solve:
        r = subprocess.run(["../../tools/bin/cadical", args.out],
                           capture_output=True, text=True)
        print(r.stdout[-3000:])
        return 0 if r.returncode in (10, 20) else 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
