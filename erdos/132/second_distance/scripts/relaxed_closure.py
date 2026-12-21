"""Relaxed closure: extend an H2 counterexample.

If S is a counterexample with second largest class d (and top class D),
a new point X keeps it a counterexample as long as every distance from X
to S is either < d, exactly d, or exactly D -- i.e. X creates no new
distance strictly between d and D, and the top class stays D.  X is only
useful if it is at distance d from at least one point of S.

The search runs over the finite pool of closure.py, in exact Q(sqrt 3)
arithmetic, and reports the best sets up to n = 12.
"""
from exact_util import S3, profile, class_mults, h2_check
from closure import POOL, show


def dist2(p, q):
    dx = p[0] - q[0]
    dy = p[1] - q[1]
    return dx * dx + dy * dy


def extensions(cur, d, D):
    out = []
    for x in POOL:
        if x in cur:
            continue
        c = 0
        ok = True
        for p in cur:
            s = dist2(x, p)
            if s == d:
                c += 1
            elif s == D:
                pass
            elif s < d:
                pass
            else:
                ok = False
                break
        if ok and c > 0:
            out.append((x, c))
    return out


def search(base, max_n=12, cap=100000):
    d2 = class_mults(base)[-2]
    D = class_mults(base)[-1]
    start = frozenset(base)
    seen = set()
    stack = [start]
    best = {}
    truncated = False
    while stack:
        if len(seen) > cap:
            truncated = True
            break
        cur = stack.pop()
        if cur in seen:
            continue
        seen.add(cur)
        pts = sorted(cur, key=lambda p: (p[0].a, p[0].b, p[1].a, p[1].b))
        mults, d2c, ok = h2_check(pts)
        if d2c is not None and d2c == d2:
            key = (d2c - len(pts), d2c)
            if len(pts) not in best or key > best[len(pts)][0]:
                best[len(pts)] = (key, pts, mults)
        if len(cur) >= max_n:
            continue
        for x, c in extensions(cur, d2, D):
            stack.append(cur | {x})
    return best, len(seen), truncated


if __name__ == "__main__":
    H = S3(0, __import__("fractions").Fraction(1, 2))
    h = __import__("fractions").Fraction(1, 2)
    base = [(S3(0), S3(0)), (S3(1), S3(0)), (S3(h), H), (H, S3(h)),
            (S3(0), S3(1)), (S3(1), S3(1))]
    best, seen, trunc = search(base)
    print("sets visited:", seen, "truncated:", trunc)
    for n in sorted(best):
        key, pts, mults = best[n]
        print("n=%2d  (m(d2)-n, m(d2))=%s  mults=%s  %s"
              % (n, key, mults, "FAILS" if key[0] >= 0 and mults[-2] > n else "ok"))
        print("      ", [show(p) for p in pts])
