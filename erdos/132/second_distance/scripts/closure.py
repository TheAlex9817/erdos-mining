"""Closure search for H2 counterexamples in Q(sqrt 3)^2.

Idea: if a finite set S has distance set V and a point X has all its
distances to S inside V, then S + {X} has the same distance set V, so the
order of the classes (and hence which one is d_2) does not change.  Adding
such points keeps a counterexample a counterexample as long as the class
that was d_2 still has more than n pairs.

Pool: all points whose two coordinates lie in
    { a + b*sqrt(3)/2 : a in {0,+-1/2,+-1,+-3/2,+-2}, b in {0,+-1,+-2} }.
All arithmetic is exact in Q(sqrt 3).
"""
from fractions import Fraction as F
from exact_util import S3, profile, h2_check

H = F(1, 2)
R3 = S3(0, H)                       # sqrt(3)/2


def coord_values():
    out = set()
    for a in (F(-2), F(-3, 2), F(-1), F(-1, 2), F(0), F(1, 2), F(1), F(3, 2), F(2)):
        for b in (-2, -1, 0, 1, 2):
            out.add(S3(a, F(b, 2)))
    return sorted(out, key=lambda s: (s.a, s.b))


COORDS = coord_values()
POOL = [(x, y) for x in COORDS for y in COORDS]


def dist2(p, q):
    dx = p[0] - q[0]
    dy = p[1] - q[1]
    return dx * dx + dy * dy


def show(p):
    return "(%s,%s)" % (p[0], p[1])


def closure(base, max_n, cap_sets=200000):
    """Maximal (<= max_n) supersets of base closed under
    'distances to the set stay inside the distance set of base'."""
    allowed = set(profile(base).keys())
    start = frozenset(base)
    seen = set()
    found = []
    stack = [start]
    while stack:
        if len(seen) > cap_sets:
            found.append(frozenset())          # marker: truncated
            break
        cur = stack.pop()
        if cur in seen:
            continue
        seen.add(cur)
        if len(cur) >= max_n:
            found.append(cur)
            continue
        ext = [x for x in POOL if x not in cur
               and all(dist2(x, p) in allowed for p in cur)]
        if not ext:
            found.append(cur)
            continue
        for x in ext:
            stack.append(cur | {x})
    return found


def run(name, base, max_n=12):
    print("=" * 70)
    print(name, " base n =", len(base), " distances:", sorted(profile(base)))
    sets = closure(base, max_n)
    sets.sort(key=lambda s: (-len(s), sorted(map(show, s))))
    best = None
    for s in sets:
        if not s:
            print(" (truncated)")
            continue
        pts = sorted(s, key=lambda p: (p[0].a, p[0].b, p[1].a, p[1].b))
        mults, d2, ok = h2_check(pts)
        if len(pts) >= 6:
            gap = (d2 - len(pts)) if d2 is not None else None
            print(" n=%2d k=%2d mults=%s m(d2)=%s gap=%s %s"
                  % (len(pts), len(mults), mults, d2, gap,
                     "H2 FAILS" if not ok else "ok"))
            print("     ", [show(p) for p in pts])
            if not ok and (best is None or gap > best[0]):
                best = (gap, pts, mults)
    if best:
        print(" BEST: gap =", best[0], " mults =", best[2])
    return best


RIM = {
    0: (S3(1), S3(0)),
    30: (R3, S3(H)),
    60: (S3(H), R3),
    90: (S3(0), S3(1)),
    120: (S3(-H), R3),
    150: (S3(0, -H), S3(H)),
    180: (S3(-1), S3(0)),
    210: (S3(0, -H), S3(-H)),
    240: (S3(-H), S3(0, -H)),
    270: (S3(0), S3(-1)),
    300: (S3(H), S3(0, -H)),
    330: (R3, S3(-H)),
}
O = (S3(0), S3(0))

if __name__ == "__main__":
    run("O + rim {0,30,60,90} + (1,1)", [O] + [RIM[a] for a in (0, 30, 60, 90)] + [(S3(1), S3(1))])
    run("O + rim {0,30,60,90}", [O] + [RIM[a] for a in (0, 30, 60, 90)])
    run("O + rim {0,30,60}", [O] + [RIM[a] for a in (0, 30, 60)])
    run("O + rim {0,60}", [O] + [RIM[a] for a in (0, 60)])
