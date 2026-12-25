#!/usr/bin/env python3
"""Independent verifier for Erdos #731 f(n) using Legendre's formula.

v_p(n!) = (n - s_p(n))/(p-1), where s_p(n) is digit sum base p.
v_p(C(2n,n)) = v_p((2n)!) - 2*v_p(n!).
"""
import sys, random, gzip

def digit_sum(n, p):
    s = 0
    while n:
        s += n % p
        n //= p
    return s

def vp_factorial(n, p):
    return (n - digit_sum(n, p)) // (p - 1)

def vp_central(n, p):
    return vp_factorial(2*n, p) - 2*vp_factorial(n, p)

def factor(m):
    d = 2
    f = {}
    x = m
    while d*d <= x:
        while x % d == 0:
            f[d] = f.get(d, 0) + 1
            x //= d
        d += 1 if d == 2 else 2
    if x > 1:
        f[x] = f.get(x, 0) + 1
    return f

def f_n(n, maxm=100000):
    m = 2
    while True:
        fac = factor(m)
        ok = True
        for p, e in fac.items():
            if vp_central(n, p) < e:
                ok = False
                break
        if not ok:
            return m
        m += 1
        if m > maxm:
            raise RuntimeError(f"not found n={n}")

def load_table(path):
    comp = {}
    opener = gzip.open if path.endswith('.gz') else open
    with opener(path, 'rt') as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            a, b = line.split()
            comp[int(a)] = int(b)
    return comp

def main():
    if len(sys.argv) < 2:
        print("usage: verify_legendre.py <computed_file_or_gz> [max_n_check]")
        print("       verify_legendre.py --random N SEED MIN MAX table.gz")
        print("       verify_legendre.py --records table.gz records.txt")
        return
    if sys.argv[1] == '--random':
        N = int(sys.argv[2])
        seed = int(sys.argv[3])
        lo = int(sys.argv[4])
        hi = int(sys.argv[5])
        table_path = sys.argv[6]
        comp = load_table(table_path)
        rng = random.Random(seed)
        ns = sorted(set(rng.randrange(lo, hi + 1) for _ in range(N)))
        mism = 0
        for n in ns:
            val = f_n(n)
            if val != comp[n]:
                mism += 1
                if mism <= 10:
                    print('MISMATCH', n, val, comp[n])
        print(f"random checked {len(ns)} terms in [{lo},{hi}], mismatches={mism}")
        return
    if sys.argv[1] == '--records':
        table_path = sys.argv[2]
        rec_path = sys.argv[3]
        comp = load_table(table_path)
        recs = []
        for line in open(rec_path):
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            a, b = line.split()
            recs.append((int(a), int(b)))
        mism = 0
        prev_max = 0
        for n, v in recs:
            got = f_n(n)
            if got != v or v <= prev_max:
                mism += 1
                print('RECORD MISMATCH', n, v, got, prev_max)
            prev_max = max(prev_max, v)
        print(f"records checked {len(recs)}, mismatches={mism}, last={recs[-1]}")
        return
    path = sys.argv[1]
    limit = int(sys.argv[2]) if len(sys.argv) > 2 else 2000
    bfile = sys.argv[3] if len(sys.argv) > 3 else None
    comp = load_table(path)
    mism = 0
    for n in range(1, limit + 1):
        if n not in comp:
            continue
        val = f_n(n)
        if val != comp[n]:
            mism += 1
            if mism <= 10:
                print('MISMATCH', n, val, comp[n])
    print(f"checked {min(limit, len(comp))} terms, mismatches={mism}")
    if bfile:
        bm = 0
        bcount = 0
        for line in open(bfile):
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            a, b = line.split()
            a, b = int(a), int(b)
            bcount += 1
            if comp.get(a) != b:
                bm += 1
                if bm <= 10:
                    print('BFILE MISMATCH', a, b, comp.get(a))
        print(f"bfile terms compared {bcount}, mismatches={bm}")

if __name__ == '__main__':
    main()
