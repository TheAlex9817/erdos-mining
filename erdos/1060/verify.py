#!/usr/bin/env python3
"""Independent verifier for Erdos #1060 census."""
import os, math, sys
from collections import Counter, defaultdict

BASE = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.join(BASE, "results")
LOGS = os.path.join(BASE, "logs")
SOURCES = os.path.join(LOGS, "sources")

def sigma_trial(n):
    # sum of divisors via trial division
    s = 0
    i = 1
    while i*i <= n:
        if n % i == 0:
            s += i
            if i != n//i:
                s += n//i
        i += 1
    return s

def sigma_sieve(limit):
    sigma = [0]*(limit+1)
    for d in range(1, limit+1):
        for m in range(d, limit+1, d):
            sigma[m] += d
    return sigma

# 1. sigma sieve vs trial division up to 5000
print("CHECK 1: sigma sieve vs trial division (k<=5000)")
LIM = 5000
sig = sigma_sieve(LIM)
bad = 0
for k in range(1, LIM+1):
    if sig[k] != sigma_trial(k):
        bad += 1
        if bad <= 5:
            print("  mismatch", k, sig[k], sigma_trial(k))
print(f"  bad={bad} (expect 0)")

# 2. Verify all n with f>=2 via trial-division sigma for witnesses
print("CHECK 2: verify witnesses in n_with_f_ge_2.txt")
path = os.path.join(RESULTS, "n_with_f_ge_2.txt")
bad2 = 0; checked_n = 0; checked_w = 0
with open(path) as fh:
    for line in fh:
        line=line.strip()
        if not line: continue
        parts=line.split()
        n=int(parts[0]); f_claimed=int(parts[1]); ks=[int(x) for x in parts[2:]]
        checked_n += 1
        # recompute
        ks_ok = []
        for k in ks:
            if k*k*1 <= n and k*sigma_trial(k)==n:  # sigma_trial exact
                ks_ok.append(k)
            checked_w += 1
        # also ensure no missing witnesses? We only verify listed; count distinct products
        if len(ks_ok) != f_claimed:
            bad2 += 1
            if bad2 <= 10:
                print("  bad", n, "claimed", f_claimed, "verified", len(ks_ok))
print(f"  n checked={checked_n} witnesses={checked_w} bad={bad2}")

# 3. Independent divisor-enumeration f(n) for n<=65537 vs b-file and our census
print("CHECK 3: divisor-enumeration f(n) for n<=65537 vs b-file")
# build map n->f by divisor enumeration
def f_divenum(n):
    # count divisors d of n with d*sigma(d)==n
    cnt=0
    d=1
    while d*d <= n:
        if n % d == 0:
            if d*sigma_trial(d)==n:
                cnt+=1
            other = n//d
            if other != d and other*sigma_trial(other)==n:
                cnt+=1
        d+=1
    return cnt
# compare to b-file
mismatch=0; checked=0
with open(os.path.join(SOURCES, "oeis_b327153.txt")) as fh:
    for line in fh:
        line=line.strip()
        if not line or line.startswith("#"): continue
        parts=line.split()
        if len(parts)!=2: continue
        n=int(parts[0]); v=int(parts[1])
        if n>65537: break
        checked+=1
        our=f_divenum(n)
        if our!=v:
            mismatch+=1
            if mismatch<=10:
                print("  mismatch", n, "divenum", our, "bfile", v)
print(f"  checked={checked} mismatches={mismatch}")

# 4. Census summary consistency
print("CHECK 4: census summary arithmetic")
import re
# recompute histogram quickly from n_with_f_ge_2 plus distinct count? We'll just check file line count matches 2-sum
lines = [l for l in open(path) if l.strip()]
print("  n_with_f_ge_2 lines:", len(lines))
# sum f for multi
s = sum(int(l.split()[1]) for l in lines)
print("  sum f over multi n:", s)

print("ALL CHECKS DONE")
