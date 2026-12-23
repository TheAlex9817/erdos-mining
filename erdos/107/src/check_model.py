#!/usr/bin/env python3
"""Independent semantic checker for a SAT model of an erdos107 signotope CNF.

Reads a DIMACS CNF and a solver model (CaDiCaL output, or a plain list of
literals), checks every clause literally, then independently re-derives the
signotope and the convexity predicates from the assignment and reports the
largest all-convex subset it finds by direct subset scan.

Exit codes: 0 = model satisfies the CNF and the semantics agree,
1 = a clause is violated or the semantics disagree, 2 = usage/parse error.
"""

import argparse
import itertools
import sys

from erdos107 import (convex4, four_subsets_of, ksubsets, max_all_convex_subset,
                      signotope_ok)


def parse_dimacs(path):
    nvars = nclauses = None
    clauses = []
    with open(path) as fh:
        for line in fh:
            line = line.strip()
            if not line or line.startswith("c"):
                continue
            if line.startswith("p"):
                _, _, nv, nc = line.split()
                nvars, nclauses = int(nv), int(nc)
                continue
            lits = [int(t) for t in line.split()]
            assert lits and lits[-1] == 0, line
            clauses.append(lits[:-1])
    if nvars is None:
        raise SystemExit("no p line in %s" % path)
    if len(clauses) != nclauses:
        raise SystemExit("clause count mismatch: %d != %d"
                         % (len(clauses), nclauses))
    return nvars, clauses


def parse_model(path):
    vals = {}
    with open(path) as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            if line.startswith("v"):
                line = line[1:]
            elif line.startswith("s") or line.startswith("c"):
                continue
            for tok in line.split():
                lit = int(tok)
                if lit == 0:
                    continue
                vals[abs(lit)] = lit > 0
    return vals


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("cnf")
    ap.add_argument("model")
    ap.add_argument("--n", type=int, required=True)
    ap.add_argument("--k", type=int, required=True)
    ap.add_argument("--scan-kmax", type=int, default=6)
    ap.add_argument("--no-a-cap", type=int, default=None)
    ap.add_argument("--no-b-cup", type=int, default=None)
    args = ap.parse_args(argv)

    nvars, clauses = parse_dimacs(args.cnf)
    vals = parse_model(args.model)
    missing = [v for v in range(1, nvars + 1) if v not in vals]
    if missing:
        print("model leaves %d variables unassigned (e.g. %s)"
              % (len(missing), missing[:5]))
    bad = 0
    for i, cl in enumerate(clauses):
        if not any((vals.get(abs(l), False) == (l > 0)) for l in cl):
            if bad < 5:
                print("VIOLATED clause #%d: %s" % (i, cl))
            bad += 1
    if bad:
        print("FAIL: %d clauses violated" % bad)
        return 1

    # Rebuild the signotope from the assignment, independently of the CNF.
    n = args.n
    tri = [t for t in ksubsets(n, 3)]
    base = len(tri)
    sign = {}
    for i, t in enumerate(tri):
        sign[t] = 1 if vals[i + 1] else -1
    ok, why = signotope_ok(sign, n)
    if not ok:
        print("FAIL: assignment is not a signotope:", why)
        return 1
    best, _ = max_all_convex_subset(sign, n, min(args.scan_kmax, n))
    print("OK: %d clauses satisfied, valid signotope" % len(clauses))
    print("largest all-convex subset found by scan (k<=%d): %d"
          % (min(args.scan_kmax, n), best))
    if best >= args.k:
        print("WARNING: found an all-convex %d-subset although the CNF "
              "forbids them" % best)
        return 1
    if args.no_a_cap:
        for s in ksubsets(n, args.no_a_cap):
            if not any(sign[t] == 1 for t in itertools.combinations(s, 3)):
                print("FAIL: %d-subset is a cap: %s" % (args.no_a_cap, s))
                return 1
        print("no %d-cap: OK" % args.no_a_cap)
    if args.no_b_cup:
        for s in ksubsets(n, args.no_b_cup):
            if not any(sign[t] == -1 for t in itertools.combinations(s, 3)):
                print("FAIL: %d-subset is a cup: %s" % (args.no_b_cup, s))
                return 1
        print("no %d-cup: OK" % args.no_b_cup)
    return 0


if __name__ == "__main__":
    sys.exit(main())
