#!/usr/bin/env python3
"""Independent verification for 727f (A002503 terms up to 200,000,000)."""
import gzip, os, random, sys
from array import array
from bisect import bisect_left

OLD = "results/reference_727e_100m.txt.gz"
BFILE = "results/b002503.txt"
ALLK = "results/all_k.txt.gz"
OLD_TOTAL = 12290859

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
    bvals = []
    for line in open(BFILE):
        p = line.split()
        if len(p) >= 2 and p[0].isdigit(): bvals.append(int(p[1]))
    assert len(bvals) == 10000

    old = gzip.open(OLD, 'rt')
    new_terms = array('I')
    mism_old = 0; seen_old = 0; total = 0; last = 0; bf_mism = 0
    with gzip.open(ALLK, 'rt') as f:
        prev = None
        for line in f:
            v = int(line)
            if prev is not None and v <= prev: raise AssertionError(('not increasing', v))
            prev = v; total += 1; last = v
            if seen_old < OLD_TOTAL:
                oline = old.readline()
                if not oline: raise AssertionError('old reference ended early')
                ov = int(oline)
                if ov != v:
                    mism_old += 1
                    if mism_old <= 5: print('PREFIX MISMATCH', seen_old+1, ov, v)
                seen_old += 1
            else:
                new_terms.append(v)
            if total <= 10000 and v != bvals[total-1]:
                bf_mism += 1
                if bf_mism <= 5: print('BFILE MISMATCH', total, v, bvals[total-1])
    rest = old.read().strip()
    old.close()
    assert not rest, 'old reference has extra terms'
    assert mism_old == 0, mism_old
    assert bf_mism == 0, bf_mism
    print('total terms:', total, 'last:', last)
    assert last == 199999999 or last > 199900000
    print('prefix 1..100000000 matches erdos/727e exactly:', seen_old, 'terms')
    print('first 10000 terms match OEIS b002503.txt')
    print('new terms in (1e8, 2e8]:', len(new_terms), 'first:', new_terms[0], 'last:', new_terms[-1])

    rng = random.Random(20261230)
    sample = [new_terms[rng.randrange(len(new_terms))] for _ in range(500)]
    bad = sum(1 for k in sample if not is_term(k))
    print('500 random new terms verified by direct Legendre: bad=', bad)
    assert bad == 0

    def member(k):
        i = bisect_left(new_terms, k)
        return i < len(new_terms) and new_terms[i] == k

    mism = 0
    for _ in range(2000):
        k = rng.randrange(100000001, 200000001)
        if member(k) != is_term(k):
            mism += 1
            if mism <= 5: print('MIXED MISMATCH', k)
    print('2000 mixed samples mismatches:', mism)
    assert mism == 0

    lo, hi = 199900000, 199999960
    a = bisect_left(new_terms, lo); b = bisect_left(new_terms, hi + 1)
    win = new_terms[a:b]
    for k in win:
        assert is_term(k), ('window term fail', k)
    mismw = 0
    for k in range(lo, hi + 1):
        if member(k) != is_term(k): mismw += 1
    print('window', lo, '..', hi, 'checked:', len(win), 'terms; mismatches=', mismw)
    assert mismw == 0
    print('ALL CHECKS PASSED')

if __name__ == '__main__':
    main()
