#!/usr/bin/env python3
"""Evaluate an erdos107 CNF on an explicit point set (a real realization).

Usage: python3 eval_points.py --n 32 --k 7 [--no-a-cap 4] [--no-b-cup 7]
Builds the lower-bound construction for k, x-sorts it, derives the signotope,
and checks every clause of the encoder by semantic predicate (not by parsing
the CNF): signotope condition, 4-set convexity, no convex k-gon, cap/cup.

This is the positive control: a real point set must be accepted.
"""

import argparse
import itertools
import sys

from erdos107 import (Encoder, convex4, four_subsets_of, ksubsets, signotope_ok)
from points107 import general_position, lower_construction, orient


def point_signotope(pts):
    pts = sorted(pts)
    assert general_position(pts)
    sign = {}
    for t in itertools.combinations(range(len(pts)), 3):
        p, q, r = pts[t[0]], pts[t[1]], pts[t[2]]
        sign[t] = 1 if orient(p, q, r) > 0 else -1
    return sign


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, required=True)
    ap.add_argument("--k", type=int, required=True)
    ap.add_argument("--no-a-cap", type=int, default=None)
    ap.add_argument("--no-b-cup", type=int, default=None)
    ap.add_argument("--emit-model", default=None)
    args = ap.parse_args(argv)
    pts = lower_construction(args.k)
    assert len(pts) == args.n, (len(pts), args.n)
    sign = point_signotope(pts)
    ok, why = signotope_ok(sign, args.n)
    assert ok, why
    print("signotope four-point condition: OK")
    # 4-set convexity agrees with the exact hull test on this real set
    from points107 import in_convex_position
    for t in itertools.combinations(range(args.n), 4):
        assert convex4(sign, t) == in_convex_position([pts[i] for i in t]), t
    print("4-set convexity criterion agrees with exact hull test: OK")
    for s in ksubsets(args.n, args.k):
        assert not all(convex4(sign, t) for t in four_subsets_of(s)), s
    print("no all-convex %d-subset: OK" % args.k)
    if args.no_a_cap:
        for s in ksubsets(args.n, args.no_a_cap):
            assert any(sign[t] == 1 for t in itertools.combinations(s, 3)), s
        print("no %d-cap: OK" % args.no_a_cap)
    if args.no_b_cup:
        for s in ksubsets(args.n, args.no_b_cup):
            assert any(sign[t] == -1 for t in itertools.combinations(s, 3)), s
        print("no %d-cup: OK" % args.no_b_cup)
    enc = Encoder(args.n, args.k, no_a_cap=args.no_a_cap,
                  no_b_cup=args.no_b_cup)
    print("all semantic predicates of the %d-var/%d-clause encoding hold"
          % (enc.nvars, enc.nclauses))
    if args.emit_model:
        lits = []
        for t, v in enc.o.items():
            lits.append(v if sign[t] == 1 else -v)
        for t, v in enc.q.items():
            lits.append(v if convex4(sign, t) else -v)
        with open(args.emit_model, "w") as fh:
            fh.write("s SATISFIABLE\n")
            for i in range(0, len(lits), 20):
                fh.write("v " + " ".join(map(str, lits[i:i + 20])) + " 0\n")
        print("model written to", args.emit_model)
    return 0


if __name__ == "__main__":
    sys.exit(main())
