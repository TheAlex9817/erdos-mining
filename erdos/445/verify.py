#!/usr/bin/env python3
import csv, math, subprocess, os

BASE=os.path.dirname(os.path.abspath(__file__))
SCAN=os.path.join(BASE,'code','scan')

def brute_L(p):
    inv={}
    for r in range(1,p):
        for s in range(1,p):
            if (r*s)%p==1:
                inv[r]=s; break
    maxempty=0
    for s in range(p):
        window=set()
        for t in range(1,p+1):
            window.add((s+t-1)%p)
            ok=any((inv.get(a) in window) for a in window if a in inv)
            if ok:
                if t-1>maxempty: maxempty=t-1
                break
    return maxempty+1

# 1. brute vs scan for p<=200
out=subprocess.check_output([SCAN,'200']).decode().splitlines()[1:]
mismatch=0
for line in out:
    p=int(line.split(',')[0]); L=int(line.split(',')[1])
    if p<3 or p>200: continue
    Lb=brute_L(p)
    if Lb!=L:
        mismatch+=1
        print('MISMATCH',p,L,Lb)
print('brute vs scan mismatches (p<=200):',mismatch)
assert mismatch==0

# 2. worst-case certificate p=47
p=47
inv={}
for r in range(1,p):
    for s in range(1,p):
        if (r*s)%p==1: inv[r]=s; break
start=16; M=16
res=[(start+i)%p for i in range(M)]
has=False
for i in range(M):
    for j in range(i+1,M):
        if (res[i]*res[j])%p==1: has=True
if any((a*a)%p==1 for a in res): has=True
print('p=47 interval',res,'contains inverse pair:',has)
assert not has
print('VERIFY OK')
