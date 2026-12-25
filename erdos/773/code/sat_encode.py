#!/usr/bin/env python3
import sys, itertools
from collections import defaultdict

def supports(n):
    pairs_by_sum=defaultdict(list)
    for i in range(1,n+1):
        for j in range(i,n+1):
            pairs_by_sum[i*i+j*j].append((i,j))
    sup=set()
    for s,ps in pairs_by_sum.items():
        if len(ps)>1:
            for a,b in itertools.combinations(ps,2):
                sup.add(tuple(sorted({a[0],a[1],b[0],b[1]})))
    return sorted(sup)

def gen(n,k,path):
    sup=supports(n)
    K=n-k  # at most K unselected z_i = not x_i
    # s[i][j], i=1..n-1, j=1..K ; id starts n+1
    def svar(i,j):
        return n + (i-1)*K + j  # j 1..K
    clauses=[]
    for H in sup:
        clauses.append([-v for v in H])
    # z_i = -x_i
    if n>=2 and K>=1:
        # i=1
        clauses.append([1, svar(1,1)])  # z1 -> s11
        for i in range(2,n):
            clauses.append([i, svar(i,1)])  # z_i -> s_i1
            clauses.append([-svar(i-1,1), svar(i,1)])
            for j in range(2,K+1):
                if j<=i:
                    if j-1<=i-1:
                        clauses.append([i, -svar(i-1,j-1), svar(i,j)])
                    if j<=i-1:
                        clauses.append([-svar(i-1,j), svar(i,j)])
        # overflow: i=2..n: not (z_i and s[i-1][K]); if i=1 and K? if K==1 z1? handled?
        for i in range(2,n+1):
            clauses.append([i, -svar(i-1,K)])
        # if K==1, overflow for i=1 impossible (z1 alone ≤1), fine
        # if K==0 (k=n): need all x true: add unit x_i
    if K==0:
        for i in range(1,n+1): clauses.append([i])
    nv=n+(n-1)*K
    with open(path,'w') as f:
        f.write(f"p cnf {nv} {len(clauses)}\n")
        for c in clauses:
            f.write(" ".join(map(str,c))+" 0\n")
    return len(sup),len(clauses),nv

if __name__=='__main__':
    n=int(sys.argv[1]); k=int(sys.argv[2]); path=sys.argv[3]
    print(gen(n,k,path))
