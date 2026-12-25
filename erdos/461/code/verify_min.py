#!/usr/bin/env python3
"""Independent verification of minimizers for Erdos #461.

Computes f(n,t) directly from definition: s_t(m) = product over primes p<t of p^v_p(m).
f(n,t) = number of distinct s_t(m) for m in [n+1, n+t].
"""
import sys

def primes_below(t):
    sieve=[True]*t
    out=[]
    for i in range(2,t):
        if sieve[i]:
            out.append(i)
            for j in range(i*i,t,i):
                sieve[j]=False
    return out

def smooth_part(m, t, primes):
    # product p^v for p<t
    res=1
    for p in primes:
        v=0
        x=m
        while x % p == 0:
            x//=p; v+=1
        if v:
            res *= p**v
    return res

def f_value(n, t, primes):
    vals=set()
    for i in range(1, t+1):
        vals.add(smooth_part(n+i, t, primes))
    return len(vals)

def verify(t, n_candidate, search_up_to=None):
    primes=primes_below(t)
    # value at candidate
    fc=f_value(n_candidate, t, primes)
    # check all n in [0, search_up_to] if provided
    best=fc
    best_n=n_candidate
    if search_up_to is not None:
        for n in range(0, search_up_to+1):
            v=f_value(n, t, primes)
            if v < best or (v==best and n<best_n):
                best=v; best_n=n
    return fc, best, best_n

if __name__=='__main__':
    t=int(sys.argv[1])
    n=int(sys.argv[2])
    upto=int(sys.argv[3]) if len(sys.argv)>3 else None
    fc,best,bestn=verify(t,n,upto)
    print(f"t={t} candidate_n={n} f(candidate)={fc} best_in_range={best} at_n={bestn}")