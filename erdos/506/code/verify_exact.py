#!/usr/bin/env python3
"""Independent exact verifier: circle through 3 points represented by its
center and squared radius as exact fractions. Different representation from
the C++ integer-key implementation, so agreement is a real cross-check."""
import sys, json, itertools
from fractions import Fraction
from itertools import combinations

def circle(p1, p2, p3):
    (x1,y1),(x2,y2),(x3,y3) = p1,p2,p3
    a = (x1*(y2-y3) - y1*(x2-x3) + (x2*y3 - x3*y2))
    if a == 0: return None
    s1,s2,s3 = x1*x1+y1*y1, x2*x2+y2*y2, x3*x3+y3*y3
    b = -((s1*(y2-y3) - y1*(s2-s3) + (s2*y3 - s3*y2)))
    c =  (s1*(x2-x3) - x1*(s2-s3) + (s2*x3 - s3*x2))
    d = -(s1*(x2*y3 - x3*y2) - x1*(s2*y3 - s3*y2) + y1*(s2*x3 - s3*x2))
    cx, cy = Fraction(-b, 2*a), Fraction(-c, 2*a)
    r2 = cx*cx + cy*cy - Fraction(d, a)
    return (cx, cy, r2)

def count(pts):
    S = set()
    for t in combinations(pts, 3):
        c = circle(*t)
        if c is not None: S.add(c)
    return len(S), S

def check_not_degenerate(pts, S):
    # not all collinear (S nonempty) and not all on one circle
    if not S: return False, "all collinear"
    if len(S) == 1:
        c = next(iter(S))
        if all((p[0]-c[0])**2 + (p[1]-c[1])**2 == c[2] for p in pts):
            return False, "all concyclic"
    return True, "ok"

if __name__ == "__main__":
    cfg = json.load(open(sys.argv[1]))
    ok_all = True
    for name, pts in cfg.items():
        pts = [tuple(p) for p in pts]
        k, S = count(pts)
        good, why = check_not_degenerate(pts, S)
        print(f"{name}: {len(pts)} points, circles={k}, admissible={good} ({why})")
        for c in sorted(S):
            print("   center=(%s,%s) r2=%s  |points on it|=%d" % (c[0], c[1], c[2], sum(1 for p in pts if (p[0]-c[0])**2+(p[1]-c[1])**2==c[2])))
        ok_all &= good
    sys.exit(0 if ok_all else 1)
