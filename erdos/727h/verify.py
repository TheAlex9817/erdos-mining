#!/usr/bin/env python3
"""Independent verification for 727h (A002503 new terms in (300,000,000, 400,000,000])."""
import gzip, random, sys
from array import array
from bisect import bisect_left

PRIOR_TOTAL = 36948756
PRIOR_LAST = 299999996
NEW = "results/new_terms_300m_400m.txt.gz"
START = 300_000_000
N = 400_000_000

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
    terms = array('I')
    prev = None
    with gzip.open(NEW, 'rt') as f:
        for line in f:
            line=line.strip()
            if not line: continue
            v = int(line)
            if v <= START or v > N:
                raise AssertionError(('out of range', v))
            if prev is not None and v <= prev:
                raise AssertionError(('not increasing', v))
            prev = v
            terms.append(v)
    assert len(terms) > 0
    print('new terms in (%d, %d]:' % (START, N), len(terms))
    print('first:', terms[0], 'last:', terms[-1])
    print('combined total terms up to %d would be %d (prior %d + new %d)' % (N, PRIOR_TOTAL + len(terms), PRIOR_TOTAL, len(terms)))
    assert terms[0] > PRIOR_LAST
    assert terms[-1] > 399_900_000

    rng = random.Random(20261232)
    sample = [terms[rng.randrange(len(terms))] for _ in range(500)]
    bad = sum(1 for k in sample if not is_term(k))
    print('500 random new terms verified by direct Legendre: bad=', bad)
    assert bad == 0

    def member(k):
        i = bisect_left(terms, k)
        return i < len(terms) and terms[i] == k

    mism = 0
    for _ in range(2000):
        k = rng.randrange(START + 1, N + 1)
        if member(k) != is_term(k):
            mism += 1
            if mism <= 5: print('MIXED MISMATCH', k)
    print('2000 mixed samples mismatches:', mism)
    assert mism == 0

    lo, hi = 399_900_000, 399_999_960
    a = bisect_left(terms, lo); b = bisect_left(terms, hi + 1)
    win = terms[a:b]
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
