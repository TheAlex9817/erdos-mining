#!/usr/bin/env python3
"""Independent verification of erdos/727b results using Legendre valuations directly."""
import gzip, random, sys

OLD_ALL = "../727/results/all_k.txt"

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
    f = {}
    x = n
    d = 2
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

def read_gz(path):
    with gzip.open(path,'rt') as f:
        return [int(x) for x in f.read().split()]

def main():
    # 1) prefix vs old all_k (terms <= 1e6)
    ours_all = [int(x) for x in open("results/all_k.txt").read().split()]
    old_all = [int(x) for x in open(OLD_ALL).read().split()]
    ours_le1m = [k for k in ours_all if k <= 1000000]
    assert ours_le1m == old_all, "prefix vs old all_k mismatch"
    print("prefix OK: terms <=1e6 match old all_k exactly:", len(ours_le1m))

    # 2) prefix vs OEIS b-file
    bvals = []
    for line in open("results/b002503.txt"):
        p = line.split()
        if len(p) >= 2 and p[0].isdigit():
            bvals.append(int(p[1]))
    assert len(bvals)==10000
    assert ours_all[:10000] == bvals, "b-file prefix mismatch"
    print("prefix OK: first 10000 terms match OEIS b-file exactly")

    # 3) new terms list consistency
    newk = read_gz("results/new_k.txt.gz")
    assert newk == [k for k in ours_all if k > 90311], "new_k inconsistent"
    print("new_vs_oeis count:", len(newk), "first:", newk[0], "last:", newk[-1])

    # 4) independent Legendre verification: first & last new term
    assert is_term(newk[0]), "first new term fails Legendre"
    assert is_term(newk[-1]), "last new term fails Legendre"
    print("first/last new terms verified by Legendre")

    # 5) random sample of new terms (>=200) + non-terms
    random.seed(20261225)
    sample_new = random.sample(newk, 500)
    bad = [k for k in sample_new if not is_term(k)]
    print("random 500 new terms bad:", len(bad))
    assert not bad

    newset = set(newk)
    # random non-terms in new range
    rng = random.sample(range(90312, 10000001), 2000)
    mism = 0
    for k in rng:
        if (k in newset) != is_term(k):
            mism += 1
            if mism < 10: print("MISMATCH", k)
    print("random 2000 sample mismatches:", mism)
    assert mism == 0

    # 6) all terms in a window near 10M
    lo, hi = 9900000, 10000000
    window_terms = [k for k in ours_all if lo <= k <= hi]
    print("window terms count:", len(window_terms))
    for k in window_terms:
        assert is_term(k), f"window term fails: {k}"
    # non-terms in window not in list
    wset = set(window_terms)
    nonterm_bad = 0
    for k in range(lo, hi+1):
        if (k in wset) != is_term(k):
            nonterm_bad += 1
            if nonterm_bad < 10: print("WINDOW MISMATCH", k)
    print("window non/term mismatches:", nonterm_bad)
    assert nonterm_bad == 0

    # 7) boundary handling
    print("is_term(10000000):", is_term(10000000))
    print("max k in all_k:", ours_all[-1])
    assert ours_all[-1] == 9999994

    # 8) new beyond 1e6
    nb = read_gz("results/new_beyond_1e6.txt.gz")
    assert nb == [k for k in ours_all if k > 1000000]
    assert nb[0] == 1000004
    print("new beyond 1e6 count:", len(nb), "first:", nb[0])

    print("ALL CHECKS PASSED")

if __name__ == "__main__":
    main()
