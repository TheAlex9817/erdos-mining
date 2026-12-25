#!/usr/bin/env python3
"""Independent verification for 727e (A002503 terms up to 100,000,000)."""
import random, sys, gzip, os

OLD = "results/reference_727d_50m.txt"
BFILE = "results/b002503.txt"
ALLK = "results/all_k.txt.gz"

def vp_factorial(n, p):
    e = 0; pk = p
    while pk <= n:
        e += n // pk; pk *= p
    return e

def vp_central_binomial(k, p):
    return vp_factorial(2*k, p) - 2*vp_factorial(k, p)

def factor(n):
    f = {}; x = n; d = 2
    while d*d <= x:
        while x % d == 0:
            f[d] = f.get(d,0)+1; x //= d
        d += 1 if d == 2 else 2
    if x > 1: f[x] = f.get(x,0)+1
    return f

def is_term(k):
    for p, a in factor(k+1).items():
        if vp_central_binomial(k, p) < 2*a:
            return False
    return True

def main():
    with gzip.open(ALLK, 'rt') as f:
        ours = [int(x) for x in f.read().split()]
    assert ours == sorted(set(ours)), "not sorted/unique"
    print("total terms:", len(ours), "last:", ours[-1])
    assert ours[-1] == 99999998

    old = [int(x) for x in open(OLD).read().split()]
    pre = [k for k in ours if k <= 50000000]
    assert pre == old, "prefix vs 727d mismatch"
    print("prefix <=5e7 matches erdos/727d exactly:", len(pre), "terms")

    bvals = []
    for line in open(BFILE):
        p = line.split()
        if len(p) >= 2 and p[0].isdigit(): bvals.append(int(p[1]))
    assert len(bvals) == 10000
    assert ours[:10000] == bvals, "OEIS prefix mismatch"
    print("first 10000 terms match OEIS b002503.txt")

    new = [k for k in ours if k > 50000000]
    print("new terms in (5e7, 1e8]:", len(new), "first:", new[0], "last:", new[-1])

    random.seed(20261227)
    sample = random.sample(new, 500)
    bad = sum(1 for k in sample if not is_term(k))
    print("500 random new terms verified by direct Legendre: bad=", bad)
    assert bad == 0

    newset = set(new)
    rng = random.sample(range(50000001, 100000001), 2000)
    mism = 0
    for k in rng:
        if (k in newset) != is_term(k):
            mism += 1
    print("2000 mixed samples mismatches:", mism)
    assert mism == 0

    lo, hi = 99900000, 99999960
    win = [k for k in new if lo <= k <= hi]
    for k in win:
        assert is_term(k), ("window term fail", k)
    wset = set(win)
    for k in range(lo, hi+1):
        assert (k in wset) == is_term(k), ("window mismatch", k)
    print("window", lo, "..", hi, "checked:", len(win), "terms; mismatches=0")
    print("ALL CHECKS PASSED")

if __name__ == "__main__":
    main()
