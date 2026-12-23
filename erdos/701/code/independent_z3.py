#!/usr/bin/env python3
"""Independent exact solver (z3 Optimize) used to cross-check the C++ values.

* all n <= 4 classes: brute force over all subfamilies
* random n = 5, 6 classes: z3 maximum intersecting subfamily
* the one n = 6 class without an integral partition certificate: z3 proves
  that no intersecting subfamily of size 12 exists (m <= 11) and finds 11.
* controls: families where Chvatal's inequality must FAIL (no down-closure)
  and where it must hold with equality.
"""
import random
import z3

def members(F):
    return [A for A in range(F.bit_length()) if F >> A & 1]

def maxstar(F, n):
    return max(sum(1 for A in members(F) if A >> x & 1) for x in range(n))

def z3_max_intersecting(F, cap=None, timeout_ms=20000):
    nz = [A for A in members(F) if A]
    xs = [z3.Bool(f"x{i}") for i in range(len(nz))]
    s = z3.Optimize()
    s.set("timeout", timeout_ms)
    for i in range(len(nz)):
        for j in range(i + 1, len(nz)):
            if nz[i] & nz[j] == 0:
                s.add(z3.Not(z3.And(xs[i], xs[j])))
    total = z3.Sum([z3.If(x, 1, 0) for x in xs])
    if cap is not None:
        s.add(total >= cap)
        r = s.check()
        if r == z3.unsat:
            return "unsat"
        if r == z3.sat:
            return "sat"
        return "unknown"
    h = s.maximize(total)
    r = s.check()
    if r != z3.sat:
        return None
    return s.lower(h).as_long()

def brute_max_intersecting(F):
    mem = [A for A in members(F) if A]
    best = 0
    for mask in range(1 << len(mem)):
        sub = [mem[i] for i in range(len(mem)) if mask >> i & 1]
        if len(sub) <= best:
            continue
        ok = True
        for i, A in enumerate(sub):
            for B in sub[i:]:
                if A & B == 0:
                    ok = False
                    break
            if not ok:
                break
        if ok:
            best = len(sub)
    return best

def load(n):
    out = []
    for line in open(f"certs/certs_n{n}.txt"):
        f = line.split()
        out.append(dict(mask=int(f[1], 16), m=int(f[3]), star=int(f[4])))
    return out

def main():
    rng = random.Random(701)

    # 1. brute force on every n <= 4 class
    for n in range(1, 5):
        cls = load(n)
        for d in cls:
            b = brute_max_intersecting(d["mask"])
            assert b == d["m"], (n, hex(d["mask"]), b, d["m"])
        print(f"n={n}: brute force agrees with all {len(cls)} certified m values")

    # 2. z3 on random n = 5, 6 classes
    for n in (5, 6):
        cls = load(n)
        sample = rng.sample(cls, 40)
        done = 0
        for d in sample:
            z = z3_max_intersecting(d["mask"])
            if z is None:
                continue
            assert z == d["m"], (n, hex(d["mask"]), z, d["m"])
            done += 1
        print(f"n={n}: z3 agrees on {done}/40 random classes")

    # 3. the class without an integral partition certificate
    F = int("7135715371fff", 16)
    assert z3_max_intersecting(F) == 11
    assert z3_max_intersecting(F, cap=12) == "unsat"
    print("special class 7135715371fff: z3 max = 11, z3 no-intersecting-family-of-12 = unsat")

    # 4. controls
    tri = sum(1 << A for A in [0b011, 0b101, 0b110])          # triangle, not down-closed
    four = sum(1 << A for A in [0b111, 0b11001, 0b101010, 0b110100])  # 123,145,246,356
    assert z3_max_intersecting(tri) == 3 and maxstar(tri, 3) == 2
    assert z3_max_intersecting(four) == 4 and maxstar(four, 3) == 2
    print("negative controls: triangle m=3>star=2; four triples m=4>star=2")
    full5 = (1 << 32) - 1
    assert z3_max_intersecting(full5, timeout_ms=120000) == 16 and maxstar(full5, 5) == 16
    print("positive control: full power set on 5 points has m = 16 = max star")

if __name__ == "__main__":
    main()
