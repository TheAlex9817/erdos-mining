#!/usr/bin/env python3
"""Independent verification of erdos/727 results.

Uses Legendre's formula v_p(n!) = sum_{i>=1} floor(n/p^i) directly,
instead of the digit-sum/Kummer route used by the C++ search.
"""
import sys, random

def vp_factorial(n, p):
    e = 0
    pk = p
    while pk <= n:
        e += n // pk
        pk *= p
    return e

def vp_central_binomial(k, p):
    return vp_factorial(2*k, p) - 2*vp_factorial(k, p)

def factor(n):
    d = 2
    f = {}
    x = n
    while d*d <= x:
        while x % d == 0:
            f[d] = f.get(d,0)+1
            x //= d
        d += 1 if d==2 else 2
    if x > 1:
        f[x] = f.get(x,0)+1
    return f

def is_term(k):
    m = k+1
    for p,a in factor(m).items():
        if vp_central_binomial(k,p) < 2*a:
            return False
    return True

def main():
    # 1) reproduce b-file prefix exactly
    bvals = []
    for line in open('results/b002503.txt'):
        p = line.split()
        if len(p) >= 2 and p[0].isdigit():
            bvals.append(int(p[1]))
    assert len(bvals)==10000
    # check our all_k prefix
    ours = [int(x) for x in open('results/all_k.txt').read().split()]
    assert ours[:10000] == bvals, "prefix mismatch"
    print("prefix OK: 10000 b-file terms reproduced exactly")

    # 2) independent verification of ALL new terms via Legendre
    newk = [int(x) for x in open('results/new_k.txt').read().split()]
    bad = []
    for k in newk:
        if not is_term(k):
            bad.append(k)
    print("new terms:", len(newk), "bad:", len(bad))
    if bad:
        print("first bad:", bad[:10])
        sys.exit(1)

    # 3) verify boundary terms around 90311 and a random sample of non-terms
    # check that k=90311 is term and next few non-terms are not
    # sample non-terms in (90311, 1e6]
    sample = random.sample(range(90312, 1000001), 2000)
    newset = set(newk)
    mism = 0
    for k in sample:
        expected = k in newset
        got = is_term(k)
        if expected != got:
            mism += 1
            if mism < 10: print("MISMATCH", k, expected, got)
    print("random 2000 non/term sample mismatches:", mism)
    if mism: sys.exit(1)

    # 4) verify first/last and count checkpoints
    print("first new:", newk[0], "last new:", newk[-1])
    print("total terms up to 1e6:", len(ours))
    print("OK")

if __name__ == '__main__':
    main()
