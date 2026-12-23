#!/usr/bin/env python3
"""Adversarial random stress test for Erdos #701 beyond n = 6.

Uses the sound one-sided formulation (equivalent to the conjecture, see
README): for every intersecting family F' on [n],
    |F'| <= max_x |{A in down(F') : x in A}|.
A positive difference would be a counterexample, so this is a genuine
falsification attempt.  Families are 2^n-bit Python integers; the down-closure
is an OR of precomputed submasks, so a trial costs microseconds.
"""
import random

def build(n):
    N = 1 << n
    submask = [0] * N
    for S in range(N):
        m = 0
        T = S
        while True:
            m |= 1 << T
            if T == 0:
                break
            T = (T - 1) & S
        submask[S] = m
    maskx = [( (1 << N) - 1) & sum(1 << A for A in range(N) if A >> x & 1) for x in range(n)]
    return submask, maskx

def down(fam, submask):
    d = 0
    for A in fam:
        d |= submask[A]
    return d

def maxstar(d, maskx):
    return max((d & mx).bit_count() for mx in maskx)

def random_max_intersecting(n, rng):
    sets = list(range(1, 1 << n))
    rng.shuffle(sets)
    if rng.random() < 0.5:
        sets.sort(key=lambda A: -A.bit_count())
    fam = []
    for A in sets:
        if all(A & B for B in fam):
            fam.append(A)
    return fam

def local_search(n, submask, maskx, rng, restarts=200, steps=200):
    best = None
    bestfam = None
    for _ in range(restarts):
        fam = set(random_max_intersecting(n, rng))
        def diff(f):
            return len(f) - maxstar(down(f, submask), maskx)
        cur = diff(fam)
        for _ in range(steps):
            A = rng.randrange(1, 1 << n)
            if A in fam:
                cand = fam - {A}
            elif all(A & B for B in fam):
                cand = fam | {A}
            else:
                continue
            d = diff(cand)
            if d >= cur:
                fam, cur = cand, d
            if best is None or cur > best:
                best, bestfam = cur, sorted(fam)
    return best, bestfam

def main():
    rng = random.Random(701)
    for n in range(7, 13):
        submask, maskx = build(n)
        worst = None
        trials = 3000
        for _ in range(trials):
            fam = random_max_intersecting(n, rng)
            diff = len(fam) - maxstar(down(fam, submask), maskx)
            if worst is None or diff > worst:
                worst = diff
        ls, fam = local_search(n, submask, maskx, rng)
        print(f"n={n}: {trials} random maximal intersecting families, worst |F'|-star = {worst}; "
              f"local search best = {ls} (family size {len(fam)})", flush=True)
        if worst > 0 or ls > 0:
            raise SystemExit(f"COUNTEREXAMPLE CANDIDATE n={n}: {fam}")

if __name__ == "__main__":
    main()
