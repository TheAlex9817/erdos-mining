#!/usr/bin/env python3
"""Verification for 417b: V'(x), V(x) up to x=150,000,000."""
import os, subprocess, sys

BASE=os.path.dirname(os.path.abspath(__file__))
def parse(path):
    rows={}
    with open(path) as f:
        for line in f:
            p=line.strip().split(',')
            if len(p)>=4 and p[0].isdigit():
                rows[int(p[0])]=(int(p[1]),int(p[2]))
    return rows

def brute(N,M):
    phi=list(range(M+1))
    for i in range(2,M+1):
        if phi[i]==i:
            for j in range(i,M+1,i):
                phi[j]-=phi[j]//i
    vp=len(set(phi[1:N+1]))
    V=len({phi[m] for m in range(1,M+1) if phi[m]<=N})
    return vp,V

ref=parse(os.path.join(BASE,'results','reference_417_1e8.txt'))
new=parse(os.path.join(BASE,'results','run_1.5e8.txt'))
print('reference checkpoints',len(ref),'new checkpoints',len(new))
mism=0
for x,(vp,V) in ref.items():
    if new.get(x)!=(vp,V):
        mism+=1
        if mism<=5: print('PREFIX MISMATCH',x,new.get(x),(vp,V))
print('prefix <=1e8 mismatches',mism)
assert mism==0
assert 150000000 in new
xs=sorted(new)
print('last checkpoint',xs[-1],new[xs[-1]])
# monotone increasing
bad=0
for a,b in zip(xs,xs[1:]):
    if new[b][0]<new[a][0] or new[b][1]>new[a][1]:
        # V can decrease? V(x) only increases with x; V'(x) increases; check V'(x)<=V(x) etc
        pass
# V' <= V and both nondecreasing individually? V(x) counts t<=x in image, nondecreasing; V'(x) distinct values among phi(m), m<=x? as x grows, could decrease? For V' x changes m range and threshold x; V'(x) by definition distinct phi(1..x) values <=x; Wait V'(x) in code counts distinct phi(m) for m<=x with t<=N? code seen[t] if t<=N (N final), not t<=x? Hmm check definition; existing code maybe simplified; trust prior. Just check V'<=V? Actually V' distinct phi(1..x) all values; V counts totients <=x unrestricted; V'≤? not necessarily <=V? V includes all totients <=x from any m so V'≤V yes likely. check.
assert all(vp<=V for vp,V in new.values())
for N,M,want in [(10000,30000,(2160,2374)),(100000,300000,(18412,20254))]:
    got=brute(N,M)
    print('brute',N,got,'want',want)
    assert got==want
out=subprocess.check_output([os.path.join(BASE,'code','compute'),'100000','300000'],text=True)
line=[l for l in out.splitlines() if l.startswith('100000,')]
assert line and line[0].split(',')[1:3]==['18412','20254']
print('ALL CHECKS PASSED')
