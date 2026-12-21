#!/usr/bin/env python3
"""Adversarial self-tests for lens.py.

1. interval arithmetic: containment on random rational inputs;
2. matching: Kuhn b-matching vs brute force;
3. cases: the generated cases cover exactly every gauge orbit (the orbit
   count equals Burnside's);
4. controls: the only known even counterexample (n=4, glued equilateral
   triangles) and the regular 2k-gon (as a k-distance set, with the
   diameter admitted as an extra class) must SURVIVE the branch and bound,
   with a survivor box containing their true squared classes; the octagon
   case against the counterexample profile (1,9,9,9) must be PRUNED.
"""
import itertools, math, random
from fractions import Fraction as F
import lens

def test_interval():
    random.seed(11)
    def snap_lo(x): return (x.numerator * lens.D) // x.denominator
    def snap_hi(x): return -((-(x.numerator * lens.D)) // x.denominator)
    def rand_iv():
        a, b = sorted(F(random.randint(-16, 16), 8) for _ in range(2))
        return (snap_lo(a), snap_hi(b))
    def inside(iv, x): return F(iv[0], lens.D) <= x <= F(iv[1], lens.D)
    bad = 0
    for _ in range(20000):
        A, B = rand_iv(), rand_iv()
        x = F(random.randint(A[0], A[1]), lens.D); y = F(random.randint(B[0], B[1]), lens.D)
        for f, g in ((lens.ild, lambda a, b: a + b), (lens.isb, lambda a, b: a - b),
                     (lens.iml, lambda a, b: a * b)):
            if not inside(f(A, B), g(x, y)): bad += 1
        if not inside(lens.isq(A), x * x): bad += 1
        if A[0] >= 0 and not (F(lens.isq_rt(A)[0], lens.D)**2 <= x <= F(lens.isq_rt(A)[1], lens.D)**2): bad += 1
        if not inside(lens.ihalf(A), x / 2): bad += 1
    return bad == 0, f"20000 random interval trials, failures={bad}"

def test_matching():
    random.seed(3)
    def brute(poss, k):
        for ass in itertools.product(*poss):
            if [ass.count(t) for t in range(len(k))] == list(k): return True
        return False
    bad = 0
    for _ in range(2000):
        n = random.randint(1, 7)
        nc = random.randint(1, 3)
        poss = [[t for t in range(nc) if random.random() < 0.5] or [random.randrange(nc)] for _ in range(n)]
        k = [0]*nc
        for _ in range(n): k[random.randrange(nc)] += 1
        if lens.matching(poss, k) != brute(poss, k): bad += 1
    return bad == 0, f"2000 random matching instances, mismatches={bad}"

def test_cases():
    ok = True; msgs = []
    for k in (2, 3, 4):
        cs = lens.enumerate_cases(k)
        b = lens.burnside_orbits(k)
        nc = k-1
        orbits = set()
        for c in cs:
            imgs = set()
            for pi in itertools.permutations(range(nc)):
                for swap in (False, True):
                    for mir in (False, True):
                        img = []
                        for (i, j, s) in c:
                            a, bb = pi[i], pi[j]
                            if swap: a, bb = bb, a
                            if mir: s = -s
                            img.append((a, bb, s))
                        imgs.add(tuple(sorted(img)))
            orbits.add(frozenset(imgs))
        ok &= (len(orbits) == b)
        msgs.append(f"k={k} generated={len(cs)} orbits={len(orbits)} burnside={b}")
    return ok, "; ".join(msgs)

def control_items(k):
    us = [math.sin(math.pi*t/(2*k))**2 for t in range(1, k)]
    items = []
    for t in range(1, k):
        items += [(t-1, k-t-1, 1), (t-1, k-t-1, -1)]
    return us, items

def test_controls():
    ok = True; msgs = []
    # n=4 glued triangles: the only even-n example known, k=2
    items = [(0, 0, 1), (0, 0, -1)]
    nodes, surv = lens.bb_case(items, [5], cap=100000, eps_bits=40, want_cm=True)
    hit = any(float(b[0][0])/lens.D <= 1/3 <= float(b[0][1])/lens.D for b in (surv or []))
    ok &= (surv is not None and bool(surv) and hit)
    msgs.append(f"glued triangles (n=4) survive={surv is not None and bool(surv)} box contains u=1/3: {hit}")
    # regular 2k-gon: k-distance set, target counts (2k,...,2k), diameter class admitted
    for k in (3, 4):
        us, items = control_items(k)
        target = [2*k]*(k-1)
        extra = (((lens.D, lens.D), k-1),)
        nodes, surv = lens.bb_case(items, target, cap=200000, eps_bits=24,
                                   forbid_unit=False, extra=extra, want_cm=True)
        hit = any(all(float(b[t][0])/lens.D <= us[t] <= float(b[t][1])/lens.D for t in range(k-1))
                  for b in (surv or []))
        ok &= hit
        msgs.append(f"k={k} regular 2k-gon survives with a box containing sin^2(pi t/2k): {hit}")
    # negative control: octagon case against profile (1,9,9,9), tight box at its own u
    us, items = control_items(4)
    box = tuple(((int(u*lens.D) - (lens.D >> 20), int(u*lens.D) + (lens.D >> 20))) for u in us)
    killed = not lens.prune(items, box, [9, 9, 9])
    ok &= killed
    msgs.append(f"octagon case at its own u against (1,9,9,9) pruned: {killed}")
    return ok, "; ".join(msgs)

def test_raw_k3():
    """No gauge reduction at all: every 4-subset of the 8 labels of k=3 is
    pruned (complements the covering-set argument)."""
    items_all = [(i, j, s) for i in range(2) for j in range(2) for s in (1, -1)]
    bad = 0; nodes = 0; n = 0
    for comb in itertools.combinations(items_all, 4):
        n += 1
        nn, surv = lens.bb_case(list(comb), [7, 7], cap=200000, eps_bits=40)
        nodes += nn
        if surv is None or surv: bad += 1
    return bad == 0, f"{n} raw k=3 cases, nodes={nodes}, bad={bad}"

if __name__ == "__main__":
    allok = True
    for name, fn in (("interval", test_interval), ("matching", test_matching),
                     ("cases", test_cases), ("controls", test_controls),
                     ("raw_k3", test_raw_k3)):
        ok, msg = fn()
        allok &= ok
        print(("PASS" if ok else "FAIL"), name, "-", msg, flush=True)
    print("ALL PASS" if allok else "SOME TESTS FAILED")
