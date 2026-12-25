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
            f[d] = f.get(d,0)+1
            x //= d
        d += 1 if d==2 else 2
    if x > 1:
        f[x] = f.get(x,0)+1
    return f

def f_n(n, maxm=100000):
    m = 2
    while True:
        fac = factor(m)
        ok = True
        for p,e in fac.items():
            if vp_central(n, p) < e:
                ok = False
                break
        if not ok:
            return m
        m += 1
        if m > maxm:
            raise RuntimeError(f"not found n={n}")

def load_table(path):
    comp={}
    opener = gzip.open if path.endswith('.gz') else open
    with opener(path,'rt') as f:
        for line in f:
            line=line.strip()
            if not line or line.startswith('#'): continue
            a,b=line.split(); comp[int(a)]=int(b)
    return comp

def main():
    if len(sys.argv) < 2:
        print("usage: verify_legendre.py <computed_file_or_gz> [max_n_check]  OR  --random N SEED")
        return
    if sys.argv[1] == '--random':
        N = int(sys.argv[2]) if len(sys.argv)>2 else 500
        seed = int(sys.argv[3]) if len(sys.argv)>3 else 1
        table_path = sys.argv[4] if len(sys.argv)>4 else 'results/f_10000000.txt.gz'
        comp = load_table(table_path)
        rng = random.Random(seed)
        # sample across range including large n
        ns = sorted(set(rng.randrange(1, 10000001) for _ in range(N)))
        # ensure large n
        for _ in range(50):
            ns.append(rng.randrange(9000000, 10000001))
        ns = sorted(set(ns))
        mism=0
        for n in ns:
            val = f_n(n)
            if val != comp[n]:
                mism+=1
                if mism<=10: print('MISMATCH',n,val,comp[n])
        print(f"random checked {len(ns)} terms, mismatches={mism}")
        return
    path = sys.argv[1]
    limit = int(sys.argv[2]) if len(sys.argv)>2 else 2000
    comp = load_table(path)
    mism=0
    for n in range(1, limit+1):
        if n not in comp: continue
        val = f_n(n)
        if val != comp[n]:
            mism+=1
            if mism<=10: print('MISMATCH',n,val,comp[n])
    print(f"checked {min(limit,len(comp))} terms, mismatches={mism}")

if __name__ == '__main__':
    main()
