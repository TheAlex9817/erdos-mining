#!/usr/bin/env python3
"""Independent verifier for Erdos #731 f(n) using Legendre's formula.

v_p(n!) = (n - s_p(n))/(p-1), where s_p(n) is digit sum base p.
v_p(C(2n,n)) = v_p((2n)!) - 2*v_p(n!).
"""
import sys, random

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

def main():
    # mode: verify file or samples
    if len(sys.argv) < 2:
        print("usage: verify_legendre.py <computed_file> [max_n_check]  OR  --samples N")
        return
    if sys.argv[1] == '--samples':
        N = int(sys.argv[2]) if len(sys.argv)>2 else 100
        # check random n up to 1e6 against computed file? Instead verify small range
        bad=0
        for n in range(1, N+1):
            # compute via legendre and compare to Kummer-based? We'll just print first 20
            pass
        # verify n=1..N against a reference computed file if given
        print("use file mode")
        return
    path = sys.argv[1]
    limit = int(sys.argv[2]) if len(sys.argv)>2 else 2000
    # load computed
    comp={}
    with open(path) as f:
        for line in f:
            line=line.strip()
            if not line or line.startswith('#'): continue
            a,b=line.split(); comp[int(a)]=int(b)
    mism=0
    for n in range(1, limit+1):
        if n not in comp: 
            continue
        val = f_n(n)
        if val != comp[n]:
            mism+=1
            if mism<=10: print('MISMATCH',n,val,comp[n])
    print(f"checked {min(limit,len(comp))} terms, mismatches={mism}")

if __name__ == '__main__':
    main()
