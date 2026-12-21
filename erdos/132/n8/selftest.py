#!/usr/bin/env python3
"""Self-tests for n8search.py.

1. exact fixed-point interval ops contain the exact rational result;
2. the bipartite matching agrees with brute force;
3. case enumeration: 870 gauge orbits (Burnside) and C(18,6) raw subsets;
4. planted solution: the regular octagon (profile {4,8,8,8}, with A,B an
   antipodal diameter pair) must survive the same branch and bound when the
   target counts are (8,8,8) and the unique-1-pair rule is disabled.
"""
import random, itertools
from fractions import Fraction as F
import n8search as S

# ---------------- exact arithmetic in Q(sqrt 2) (octagon coordinates) ----
class Q2:
    __slots__ = ("a", "b")
    def __init__(self, a, b=0): self.a = F(a); self.b = F(b)
    def __add__(self, o): return Q2(self.a + o.a, self.b + o.b)
    def __sub__(self, o): return Q2(self.a - o.a, self.b - o.b)
    def __mul__(self, o): return Q2(self.a*o.a + 2*self.b*o.b, self.a*o.b + self.b*o.a)
    def __eq__(self, o): return self.a == o.a and self.b == o.b
    def __hash__(self): return hash((self.a, self.b))
    def __repr__(self): return f"({self.a}+{self.b}*sqrt2)"
    def fl(self): return float(self.a) + float(self.b) * 2**0.5

def test_interval():
    random.seed(11)
    def snap_lo(x): return (x.numerator * S.D) // x.denominator
    def snap_hi(x): return -((-(x.numerator * S.D)) // x.denominator)
    def rand_iv():
        a, b = sorted(F(random.randint(-16, 16), 8) for _ in range(2))
        return (snap_lo(a), snap_hi(b))
    def inside(iv, x): return F(iv[0], S.D) <= x <= F(iv[1], S.D)
    bad = 0
    for _ in range(20000):
        A, B = rand_iv(), rand_iv()
        x = F(random.randint(A[0], A[1]), S.D); y = F(random.randint(B[0], B[1]), S.D)
        for f, g in ((S.ild, lambda a, b: a + b), (S.isb, lambda a, b: a - b),
                     (S.iml, lambda a, b: a * b)):
            if not inside(f(A, B), g(x, y)): bad += 1
        if not inside(S.isq(A), x * x): bad += 1
        if A[0] >= 0 and not (F(S.isq_rt(A)[0], S.D)**2 <= x <= F(S.isq_rt(A)[1], S.D)**2): bad += 1
        if not inside(S.ihalf(A), x / 2): bad += 1
    return bad == 0, f"20000 random interval trials, failures={bad}"

def test_matching():
    random.seed(3)
    def brute(poss, k):
        for ass in itertools.product(*poss):
            if [ass.count(t) for t in range(3)] == list(k): return True
        return False
    bad = 0
    for _ in range(2000):
        n = random.randint(1, 7)
        poss = [[t for t in range(3) if random.random() < 0.5] or [random.randrange(3)] for _ in range(n)]
        k = [0, 0, 0]
        for _ in range(n): k[random.randrange(3)] += 1
        if S.matching_possible(poss, k) != brute(poss, k): bad += 1
    return bad == 0, f"2000 random matching instances, mismatches={bad}"

def test_cases():
    cases = S.enumerate_cases()
    b = S.burnside_orbits()
    from math import comb
    return (len(cases) == 870 and b == 870), f"orbits={len(cases)}, burnside={b}, raw subsets=C(18,6)={comb(18,6)}"

def octagon():
    """Regular octagon with circumradius 1/2, A=(-1/2,0), B=(1/2,0),
    translated so that A=(0,0), B=(1,0).  Coordinates in Q(sqrt2)."""
    h = Q2(0, F(1, 2))          # sqrt2/2
    zero, one = Q2(0), Q2(1)
    circ = [(one, zero), (h, h), (zero, one), (Q2(0,-F(1,2)), h),
            (Q2(-1), zero), (Q2(0,-F(1,2)), Q2(0,-F(1,2))), (zero, Q2(-1)), (h, Q2(0,-F(1,2)))]
    pts = [(Q2(F(1,2)) + c[0]*Q2(F(1,2)), c[1]*Q2(F(1,2))) for c in circ]
    # A is circ[4], B is circ[0]; translate by -(A.x, A.y)
    ax, ay = pts[4]
    pts = [(p[0] - ax, p[1] - ay) for p in pts]
    return pts

def test_octagon():
    pts = octagon()
    if not (pts[4] == (Q2(0), Q2(0)) and pts[0] == (Q2(1), Q2(0))):
        return False, "octagon normalisation failed"
    ds = {}
    for a in range(8):
        for b in range(a + 1, 8):
            dx = pts[a][0] - pts[b][0]; dy = pts[a][1] - pts[b][1]
            ds.setdefault(dx*dx + dy*dy, []).append((a, b))
    counts = sorted(len(c) for c in ds.values())
    if counts != [4, 8, 8, 8]:
        return False, f"octagon profile {counts}"
    vals = sorted(ds, key=lambda d: d.fl())
    u, v, w = vals[0], vals[1], vals[2]
    items = []
    for idx in range(8):
        if idx in (0, 4): continue
        p = pts[idx]
        a2 = p[0]*p[0] + p[1]*p[1]
        b2 = (p[0]-Q2(1))*(p[0]-Q2(1)) + p[1]*p[1]
        ii = [t for t, cv in enumerate((u, v, w)) if a2 == cv]
        jj = [t for t, cv in enumerate((u, v, w)) if b2 == cv]
        if len(ii) != 1 or len(jj) != 1: return False, f"octagon point {idx} labels {(ii, jj)}"
        items.append((ii[0], jj[0], 1 if p[1].fl() > 0 else -1))
    if len(items) != 6 or any(items.count(it) > 1 for it in items):
        return False, "octagon items invalid"
    nodes, surv = S.bb_case(items, cap=400000, eps_bits=30, target=(8, 8, 8), forbid_unit=False, extra=(((S.D, S.D), 3),))
    if not surv:
        return False, f"octagon solution was pruned (nodes={nodes})"
    target = (u.fl(), v.fl(), w.fl())
    def contains(b, t, x): return float(b[t][0])/S.D - 1e-6 <= x <= float(b[t][1])/S.D + 1e-6
    ok = any(all(contains(b, t, target[t]) for t in range(3)) for b in surv)
    return ok, f"octagon: {len(surv)} survivor boxes, one near the expected point: {ok} target={target}"

if __name__ == "__main__":
    allok = True
    for name, fn in (("interval", test_interval), ("matching", test_matching),
                     ("cases", test_cases), ("octagon", test_octagon)):
        ok, msg = fn()
        allok &= ok
        print(("PASS" if ok else "FAIL"), name, "-", msg, flush=True)
    print("ALL PASS" if allok else "SOME TESTS FAILED")
