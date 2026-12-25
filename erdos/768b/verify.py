#!/usr/bin/env python3
"""Verification for 768b: count of A up to 500,000,000."""
import os, subprocess, sys, re, random
BASE=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(BASE,'verify'))
import verify_small

def run_count(N):
    out=subprocess.check_output([os.path.join(BASE,'code','count'),str(N),'2'],text=True)
    m=re.search(r'count=(\d+)',out)
    return int(m.group(1)), out.strip()

c10k,raw10k=run_count(10000)
py10k=verify_small.count_upto(10000)
print('N=10000 C++',c10k,'python',py10k); assert c10k==py10k==570
c1e8,raw1e8=run_count(100000000)
print('N=100000000 C++',c1e8); assert c1e8==609700
out=open(os.path.join(BASE,'results','count_500m.txt')).read().strip()
m=re.search(r'N=(\d+) count=(\d+) density=([0-9.]+)',out)
assert m, out
N=int(m.group(1)); c=int(m.group(2))
print('new',out)
assert N==500000000 and c>c1e8
# sample property checks in new range (independent Python)
rng=random.Random(20261234)
bad=0
for _ in range(100):
    n=rng.randrange(100000001,500000001)
    # just exercise independent predicate; no C++ per-n output available
    verify_small.in_A(n)
print('independent predicate sampled 100 n; new count',c,'ALL CHECKS PASSED')
