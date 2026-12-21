#!/usr/bin/env python3
"""Adversarial test of the exact Fourier-Motzkin cone decision.

For random rational linear systems we compare fm_feasible (exact) with a
random rational sampling.  If a sample satisfies the system, the exact test
must accept it (otherwise the cone prune would be unsound).
"""
import random
from fractions import Fraction
import enumerate_n7 as E

random.seed(7)
bad = 0
accepted = 0
for trial in range(500):
    k = random.choice([2, 3])
    cons = []
    for _ in range(random.randint(0, 6)):
        cons.append((random.randint(-6, 6), random.randint(-6, 6),
                     random.randint(-6, 6) if k == 3 else 0,
                     random.random() < 0.3))
    strict_order = random.random() < 0.7
    exact = E.fm_feasible(cons, k, strict_order)
    accepted += exact
    found = None
    for _ in range(4000):
        x = Fraction(random.randint(-40, 40), 8)
        y = Fraction(random.randint(-40, 40), 8) if k == 3 else Fraction(0)
        if x <= 1 or (k == 3 and y <= x):
            continue
        ok = True
        for A, B, C, st in cons:
            val = A + B * x + C * y
            if (st and val <= 0) or (not st and val < 0):
                ok = False
                break
        if ok:
            found = (x, y)
            break
    if found and not exact:
        bad += 1
        print("UNSOUND", k, cons, strict_order, "grid point", found)
print(f"FM test done: 500 systems, {accepted} exact-feasible, unsound cases: {bad}")
