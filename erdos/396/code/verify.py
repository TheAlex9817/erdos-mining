#!/usr/bin/env python3
"""
Independent verification for the Erdős #396 / A375077 census package.

Checks:
  1. Equality of the two independent C runs (census.c event method and
     verify_direct.c direct-factorization method), including all checkpoints,
     final E_k counts and first witness/non-governor records.
  2. The published Ford-Konyagin Table 1 E_0 counts at 10^5..10^9.
  3. Full independent Python brute force up to N0=100000 (SPF + Legendre/Kummer).
  4. Exact witness checks for OEIS A375077 a(1)..a(9).
  5. Exact non-governor witness checks at n=9,345,089 (k=5,6), plus the
     published k=2,3,4 non-governor minima (40,664; 1,441,378; 2,366,563).
"""
import sys, math, re
from pathlib import Path

K = 8
N0 = 100000

def parse_output(text):
    checks = {}
    counts = {}
    first_wit = {}
    first_ng = {}
    for line in text.splitlines():
        if line.startswith('CHECK '):
            a = line.split()
            N = int(a[1])
            checks[N] = [int(x) for x in a[2:2+K+1]]
        elif line.startswith('counts:'):
            for m in re.finditer(r'E(\d+)=(\d+)', line):
                counts[int(m.group(1))] = int(m.group(2))
        elif line.startswith('first_wit:'):
            for m in re.finditer(r'a(\d+)=(\d+)', line):
                first_wit[int(m.group(1))] = int(m.group(2))
        elif line.startswith('first_nongov:'):
            for m in re.finditer(r'ng(\d+)=(\d+)', line):
                first_ng[int(m.group(1))] = int(m.group(2))
    return checks, counts, first_wit, first_ng

def spf_sieve(n):
    spf = list(range(n+1))
    for i in range(2, int(n**0.5)+1):
        if spf[i] == i:
            for j in range(i*i, n+1, i):
                if spf[j] == j:
                    spf[j] = i
    return spf

def factor_with_spf(m, spf):
    out = []
    while m > 1:
        p = spf[m]; e = 0
        while m % p == 0:
            m //= p; e += 1
        out.append((p, e))
    return out

def vp_fact(n, p):
    s = 0
    while n:
        n //= p; s += n
    return s

def vp_binom(n, p):
    return vp_fact(2*n, p) - 2*vp_fact(n, p)

def factor_trial(m):
    res = []
    x = m
    d = 2
    while d*d <= x:
        if x % d == 0:
            e = 0
            while x % d == 0:
                x //= d; e += 1
            res.append((d, e))
        d = 3 if d == 2 else d + 2
    if x > 1:
        res.append((x, 1))
    return res

def is_governor(m):
    for p, e in factor_trial(m):
        if e > vp_binom(m, p):
            return False
    return True

def is_witness(n, k):
    """Exact check: product_{i=0}^k (n-i) divides C(2n,n)."""
    dem = {}
    for i in range(k+1):
        for p, e in factor_trial(n - i):
            dem[p] = dem.get(p, 0) + e
    for p, e in dem.items():
        if e > vp_binom(n, p):
            return False, (p, e, vp_binom(n, p))
    return True, None

def python_prefix(N):
    spf = spf_sieve(N)
    counts = [0]*(K+1)
    first_wit = [None]*(K+1)
    first_ng = [None]*(K+1)
    gov = [False]*(N+1)
    fac = [None]*(N+1)
    for n in range(1, N+1):
        fac[n] = factor_with_spf(n, spf)
        gov[n] = all(e <= vp_binom(n, p) for p, e in fac[n])
    for n in range(1, N+1):
        dem = {}
        maxk = min(K, n-1)
        kmax = -1
        for k in range(maxk+1):
            for p, e in fac[n-k]:
                dem[p] = dem.get(p, 0) + e
            if any(d > vp_binom(n, p) for p, d in dem.items()):
                break
            kmax = k
        if kmax >= 0:
            for k in range(kmax+1):
                counts[k] += 1
                if first_wit[k] is None:
                    first_wit[k] = n
                if first_ng[k] is None and not all(gov[n-i] for i in range(k+1)):
                    first_ng[k] = n
    return counts, first_wit, first_ng

def main():
    root = Path(__file__).resolve().parent.parent
    main_log = Path(sys.argv[1]) if len(sys.argv) > 1 else root/'logs/census_1e9.log'
    ver_log  = Path(sys.argv[2]) if len(sys.argv) > 2 else root/'logs/verify_direct_1e9.log'
    mc, mcounts, mfw, mng = parse_output(main_log.read_text())
    vc, vcounts, vfw, vng = parse_output(ver_log.read_text())

    print('== 1. Compare census.c and verify_direct.c outputs ==')
    assert mc == vc, 'checkpoint mismatch'
    assert mcounts == vcounts, 'final counts mismatch'
    assert mfw == vfw, 'first witnesses mismatch'
    assert mng == vng, 'first non-governor mismatch'
    print('PASS: all checkpoints (10..10^9), final counts, first witnesses and first non-governor records match exactly.')

    print('== 2. Published Ford-Konyagin Table 1 E_0 counts ==')
    fk = {10**5:11360, 10**6:118094, 10**7:1211889, 10**8:12325351, 10**9:123795966}
    for N, val in fk.items():
        assert mc[N][0] == val, (N, mc[N][0], val)
        print(f'  E0({N}) = {mc[N][0]} == published {val}')
    print('PASS: E_0 prefix counts agree with Ford-Konyagin Table 1 at 10^5..10^9.')

    print('== 3. Full independent Python brute force up to', N0, '==')
    pc, pfw, png = python_prefix(N0)
    assert pc == mc[N0], (pc, mc[N0])
    for k in range(K+1):
        if pfw[k] is not None:
            assert mfw[k] == pfw[k], (k, mfw[k], pfw[k])
        if png[k] is not None:
            assert mng[k] == png[k], (k, mng[k], png[k])
    print('  Python counts up to 100000:', pc)
    print('  Python first witnesses <=100000:', {k:v for k,v in enumerate(pfw) if v})
    print('  Python first non-governor <=100000:', {k:v for k,v in enumerate(png) if v})
    print('PASS: Python brute force agrees with both C runs up to 100000.')

    print('== 4. OEIS A375077 witnesses a(1)..a(9) ==')
    oeis = {1:2,2:2480,3:8178,4:45153,5:3648841,6:7979090,
            7:101130029,8:339949252,9:1019547844}
    for k, n in oeis.items():
        ok, bad = is_witness(n, k)
        assert ok, (k, n, bad)
        if k <= 8:
            assert mfw[k] == n, (k, mfw[k], n)
        print(f'  a({k}) = {n}: exact divisibility OK')
    print('PASS: a(1)..a(8) reproduced by the exhaustive census; a(9) witness also verified.')

    print('== 5. Non-governor witnesses ==')
    # Published docs values k=2,3,4 and new k=5,6 exact value from census
    pub = {2:40664, 3:1441378, 4:2366563}
    for k, n in pub.items():
        assert mng[k] == n, (k, mng[k], n)
        ok, bad = is_witness(n, k)
        assert ok and not all(is_governor(n-i) for i in range(k+1))
        print(f'  k={k}: smallest non-governor witness {n} (matches Dehorty docs); witness OK')
    for k in (1,5,6):
        n = mng[k]
        assert n > 0
        ok, bad = is_witness(n, k)
        assert ok, (k, n, bad)
        flags = [is_governor(n-i) for i in range(k+1)]
        assert not all(flags), (k, n, flags)
        print(f'  k={k}: first non-governor witness {n}; governor flags={flags}; witness OK')
    # verify 9345089 for both k=5 and k=6
    n = 9345089
    assert mng[5] == n and mng[6] == n
    for k in (5,6):
        ok, bad = is_witness(n, k); assert ok
        flags = [is_governor(n-i) for i in range(k+1)]
        assert not all(flags)
        print(f'  n={n}, k={k}: witness OK, governor flags={flags}')
    print('PASS: non-governor witness checks succeeded.')

    print('== SUMMARY ==')
    print('Final counts at N=10^9:', ' '.join(f'E{k}={mcounts[k]}' for k in range(K+1)))
    print('First witnesses:', ' '.join(f'a{k}={mfw[k]}' for k in range(1,K+1)))
    print('First non-governor:', ' '.join(f'ng{k}={mng[k]}' for k in range(K+1)))
    print('ALL VERIFICATION CHECKS PASSED')

if __name__ == '__main__':
    main()
