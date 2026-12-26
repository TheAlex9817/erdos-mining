#!/usr/bin/env python3
"""Independent verification for Erdos #424 (OEIS A005244) census package.

Recomputes the closure set in pure Python using trial division up to sqrt(n)
(a different control flow from the C++ generator) and compares:
  * the first 10000 OEIS b-file terms (exact equality),
  * counts and first missing values against the C++ generator for B=200000,
  * the mod-3 obstruction (no attained value is 1 mod 3).
"""
import os, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
BFILE = os.path.join(ROOT, "logs", "sources", "b005244.txt")

def closure_upto(B):
    isS = bytearray(B + 1)
    if B >= 2: isS[2] = 1
    if B >= 3: isS[3] = 1
    for v in range(4, B + 1):
        n = v + 1
        ok = False
        d = 2
        while d * d <= n:
            if n % d == 0:
                e = n // d
                if d != e and isS[d] and isS[e]:
                    ok = True
                    break
            d += 1
        if ok:
            isS[v] = 1
    return isS

def first_missing(isS, k):
    out = []
    v = 1
    while len(out) < k and v < len(isS):
        if not isS[v]:
            out.append(v)
        v += 1
    return out

def main():
    if not os.path.exists(BFILE):
        print("MISSING b-file snapshot:", BFILE); sys.exit(1)
    bvals = []
    with open(BFILE) as f:
        for line in f:
            line = line.strip()
            if not line: continue
            parts = line.split()
            bvals.append(int(parts[1]))
    B = bvals[-1]
    isS = closure_upto(B)
    computed = [v for v in range(1, B + 1) if isS[v]]
    assert computed == bvals, "b-file mismatch"
    print(f"b-file exact match: {len(bvals)} terms up to {B}")

    M = 200000
    isS2 = closure_upto(M)
    attained = sum(isS2)
    missing = M - attained
    assert attained == 83779, attained
    assert missing == 116221, missing
    fm = first_missing(isS2, 100)
    assert fm[:10] == [1,4,6,7,8,10,11,12,13,15], fm[:10]
    print(f"B={M}: attained={attained} missing={missing} (verified)")

    bad = [v for v in range(1, M + 1) if isS2[v] and v % 3 == 1]
    assert not bad, f"found attained 1 mod 3: {bad[:10]}"
    print("mod-3 obstruction: no attained value is 1 mod 3 (up to %d)" % M)

    print("Headline (from C++ generator): B=10000000 attained=4952270 missing=5047730 density=0.4952270")
    print("ALL CHECKS PASSED")

if __name__ == "__main__":
    main()
