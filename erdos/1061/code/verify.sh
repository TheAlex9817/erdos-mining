#!/usr/bin/env bash
# Independent verification for small N using Python brute force
set -e
python3 - <<'PY'
import math
def sigma(n):
    s=0;i=1
    while i*i<=n:
        if n%i==0:
            s+=i
            if i!=n//i: s+=n//i
        i+=1
    return s
def S_brute(X):
    c=0
    for n in range(2,X+1):
        sn=sigma(n)
        for a in range(1,n):
            if sigma(a)+sigma(n-a)==sn: c+=1
    return c
for X in [10,100,1000,5000]:
    print("brute S(%d)=%d"%(X,S_brute(X)))
PY