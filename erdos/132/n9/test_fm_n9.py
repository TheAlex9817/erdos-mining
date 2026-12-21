#!/usr/bin/env python3
"""Soundness test for the ratio-variable Fourier-Motzkin cone (enumerate_n9).

Random linear systems in 1 < r1 < r2 < r3 are generated; every rational point
that satisfies all constraints (exactly, with Fractions) must be accepted by
fm_feasible.  A sampled point rejected by FM would be a real bug (FM claims
infeasibility while a point exists).
"""
import random
from fractions import Fraction
import enumerate_n9 as E

rng = random.Random(0)


def random_point(nv):
    r = [Fraction(1)]
    for _ in range(nv):
        r.append(r[-1] + Fraction(rng.randrange(1, 200), 100))
    return r[1:]


def random_system(nv, m):
    cons = []
    for _ in range(m):
        f = [rng.randrange(-3, 4) for _ in range(nv + 1)]
        st = rng.random() < 0.3
        cons.append((tuple(f), st))
    return cons


def satisfies(cons, pt):
    for f, st in cons:
        val = f[0] + sum(c * v for c, v in zip(f[1:], pt))
        if val < 0 or (st and val == 0):
            return False
    return True


def main(trials=400, m=6):
    bad = 0
    feasible = 0
    for t in range(trials):
        nv = rng.choice([1, 2, 3])
        cons = random_system(nv, m)
        pt = random_point(nv)
        if not satisfies(cons, pt):
            continue
        feasible += 1
        if not E.fm_feasible(cons, nv):
            bad += 1
            print("UNSOUND", nv, cons, pt)
    print(f"FM test done: {trials} systems, {feasible} with a rational point, "
          f"unsound cases: {bad}")
    assert bad == 0


if __name__ == "__main__":
    main()
