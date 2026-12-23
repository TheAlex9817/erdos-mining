#!/usr/bin/env python3
"""SAT encoding of the x-sorted signotope relaxation of the Erdos-Szekeres problem.

Problem 107: f(n) is the least N such that every N points of R^2 in general
position contain n points in convex position.  Conjecture: f(n) = 2^(n-2)+1.

This encoder uses labels 0..N-1 sorted by increasing x-coordinate.

Variables
  o(a,b,c)  for a<b<c     orientation sign of the triple:
                         +1 = counterclockwise (positive determinant)
  q(a,b,c,d) for a<b<c<d  convexity indicator of the 4-set, DEFINED by
                         q <-> (o(a,b,c) == o(a,b,d)) and (o(a,c,d) == o(b,c,d))

Clauses
  * signotope four-point condition: for every a<b<c<d the sequence
        (o(a,b,c), o(a,b,d), o(a,c,d), o(b,c,d))
    has at most one sign change (8 forbidden patterns out of 16).
  * the 8 clauses reifying q.
  * for every k-subset: at least one of its 4-subsets is NON-convex (forbids a
    convex k-gon, because a point set is in convex position iff every
    4-subset is).
  * optional: no a-cap (every a-subset has a positive triple) and
    no b-cup (every b-subset has a negative triple).

Every real point set yields such a signotope, so UNSAT proves f(n) <= N.
SAT does NOT disprove anything: a signotope need not be realizable.
"""

import argparse
import itertools
import sys
from math import comb

SIGNOTOPE_FORBIDDEN = [
    (1, 1, -1, 1), (1, -1, 1, 1), (1, -1, 1, -1), (1, -1, -1, 1),
    (-1, 1, 1, -1), (-1, 1, -1, 1), (-1, 1, -1, -1), (-1, -1, 1, -1),
]


def triples(n):
    return itertools.combinations(range(n), 3)


def quads(n):
    return itertools.combinations(range(n), 4)


def ksubsets(n, k):
    return itertools.combinations(range(n), k)


def four_subsets_of(s):
    return itertools.combinations(s, 4)


class Encoder:
    def __init__(self, n, k, no_a_cap=None, no_b_cup=None,
                 fix_orientation=False):
        self.n, self.k = n, k
        self.no_a_cap, self.no_b_cup = no_a_cap, no_b_cup
        self.fix_orientation = fix_orientation
        self.o = {t: i + 1 for i, t in enumerate(triples(n))}
        base = comb(n, 3)
        self.q = {t: base + i + 1 for i, t in enumerate(quads(n))}
        self.nvars = comb(n, 3) + comb(n, 4)
        nclauses = 16 * comb(n, 4) + comb(n, k)
        if fix_orientation:
            nclauses += 1
        if no_a_cap:
            nclauses += comb(n, no_a_cap)
        if no_b_cup:
            nclauses += comb(n, no_b_cup)
        self.nclauses = nclauses

    # -- clause generators -------------------------------------------------
    def signotope_clauses(self):
        for a, b, c, d in quads(self.n):
            A = self.o[(a, b, c)]
            B = self.o[(a, b, d)]
            C = self.o[(a, c, d)]
            D = self.o[(b, c, d)]
            for sA, sB, sC, sD in SIGNOTOPE_FORBIDDEN:
                yield [-sA * A, -sB * B, -sC * C, -sD * D]

    def reification_clauses(self):
        for a, b, c, d in quads(self.n):
            A = self.o[(a, b, c)]
            B = self.o[(a, b, d)]
            C = self.o[(a, c, d)]
            D = self.o[(b, c, d)]
            Q = self.q[(a, b, c, d)]
            # Q -> (A == B)
            yield [-Q, -A, B]
            yield [-Q, A, -B]
            # Q -> (C == D)
            yield [-Q, -C, D]
            yield [-Q, C, -D]
            # (A == B) and (C == D) -> Q
            yield [Q, A, B, C, D]
            yield [Q, A, B, -C, -D]
            yield [Q, -A, -B, C, D]
            yield [Q, -A, -B, -C, -D]

    def nogon_clauses(self):
        for s in ksubsets(self.n, self.k):
            yield [-self.q[t] for t in four_subsets_of(s)]

    def cap_cup_clauses(self):
        if self.no_a_cap:
            for s in ksubsets(self.n, self.no_a_cap):
                yield [self.o[t] for t in itertools.combinations(s, 3)]
        if self.no_b_cup:
            for s in ksubsets(self.n, self.no_b_cup):
                yield [-self.o[t] for t in itertools.combinations(s, 3)]

    def all_clauses(self):
        yield from self.signotope_clauses()
        yield from self.reification_clauses()
        yield from self.nogon_clauses()
        yield from self.cap_cup_clauses()
        if self.fix_orientation:
            yield [self.o[(0, 1, 2)]]

    def write_dimacs(self, path):
        with open(path, "w") as fh:
            fh.write("c erdos107 signotope relaxation n=%d k=%d"
                     % (self.n, self.k))
            if self.no_a_cap:
                fh.write(" no_%d_cap" % self.no_a_cap)
            if self.no_b_cup:
                fh.write(" no_%d_cup" % self.no_b_cup)
            if self.fix_orientation:
                fh.write(" orientation_fixed")
            fh.write("\n")
            fh.write("p cnf %d %d\n" % (self.nvars, self.nclauses))
            written = 0
            for cl in self.all_clauses():
                fh.write(" ".join(map(str, cl)) + " 0\n")
                written += 1
            assert written == self.nclauses, (written, self.nclauses)
        return self.nvars, self.nclauses


# -- semantic validation of an assignment ----------------------------------

def signotope_ok(sign, n):
    """sign: dict triple -> +-1.  Check the four-point condition directly."""
    for a, b, c, d in quads(n):
        seq = [sign[(a, b, c)], sign[(a, b, d)], sign[(a, c, d)], sign[(b, c, d)]]
        changes = sum(1 for i in range(3) if seq[i] != seq[i + 1])
        if changes > 1:
            return False, (a, b, c, d, seq)
    return True, None


def convex4(sign, t):
    a, b, c, d = t
    return (sign[(a, b, c)] == sign[(a, b, d)]
            and sign[(a, c, d)] == sign[(b, c, d)])


def max_all_convex_subset(sign, n, kmax, ktarget=None):
    """Largest k <= kmax such that some k-subset has all 4-subsets convex.

    For ktarget (if given) reports whether some ktarget-subset is all convex.
    """
    best = 3
    for k in range(4, kmax + 1):
        found = False
        for s in ksubsets(n, k):
            if all(convex4(sign, t) for t in four_subsets_of(s)):
                found = True
                break
        if found:
            best = k
    hit_target = None
    if ktarget is not None and ktarget > kmax:
        hit_target = any(all(convex4(sign, t) for t in four_subsets_of(s))
                         for s in ksubsets(n, ktarget))
    return best, hit_target


# -- signotope enumeration for self tests -----------------------------------

def enumerate_signotopes(n):
    """All +-1 labellings of the triples of [n] satisfying the 4-point condition."""
    ts = list(triples(n))
    idx = {t: i for i, t in enumerate(ts)}
    qidx = [[idx[(a, b, c)], idx[(a, b, d)], idx[(a, c, d)], idx[(b, c, d)]]
            for a, b, c, d in quads(n)]
    out = []
    for bits in itertools.product((1, -1), repeat=len(ts)):
        ok = True
        for i, j, k, l in qidx:
            A, B, C, D = bits[i], bits[j], bits[k], bits[l]
            if (A != B) + (B != C) + (C != D) > 1:
                ok = False
                break
        if ok:
            out.append(dict(zip(ts, bits)))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--n", type=int, required=True)
    ap.add_argument("--k", type=int, required=True)
    ap.add_argument("--no-a-cap", type=int, default=None)
    ap.add_argument("--no-b-cup", type=int, default=None)
    ap.add_argument("--fix-orientation", action="store_true")
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)
    enc = Encoder(args.n, args.k, no_a_cap=args.no_a_cap,
                  no_b_cup=args.no_b_cup,
                  fix_orientation=args.fix_orientation)
    nv, nc = enc.write_dimacs(args.out)
    print("wrote %s: %d vars, %d clauses" % (args.out, nv, nc))
    return 0


if __name__ == "__main__":
    sys.exit(main())
