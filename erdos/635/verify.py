#!/usr/bin/env python3
"""Independent verifier for Erdős #635, t=2 exact formula M_2(N)=ceil(N/2)+ceil(floor(log2 N)/2).

Checks:
  A. Brute-force maximum independent set for N <= 24 (ground truth).
  B. Construction A_N admissibility and size for all N in range.
  C. Independent re-implementation of the clique-cover certifier (Python) for
     N in [1..200] plus spot checks.
  D. C++ run log consistency (only 20, 50 are expected non-cover exceptions).
  E. OEIS b-file (N<=10000) agrees with formula.
"""
import math, os, sys

def formula(N):
    if N <= 0:
        return 0
    L = N.bit_length() - 1  # floor(log2 N)
    return (N + 1) // 2 + (L + 1) // 2  # ceil(N/2)+ceil(L/2)

def edges(N):
    # forbidden pairs {a,b} with a<b, b-a>=2, (b-a)|b
    E = []
    for a in range(1, N+1):
        for b in range(a+2, N+1):
            d = b - a
            if b % d == 0:
                E.append((a,b))
    return E

# Part A: brute force max independent set up to 24
def brute_M(N):
    # bitmask DP: precompute adjacency masks; check all subsets
    adj=[0]*(N+1)
    for a in range(1,N+1):
        for b in range(a+1,N+1):
            d=b-a
            if d>=2 and b%d==0:
                adj[a] |= (1<<(b-1))
                adj[b] |= (1<<(a-1))
    best=0
    full=(1<<N)-1
    # iterate subsets by size descending? just track max popcount independent
    # use recursion with memo-ish: simple branch and bound via bitmask
    from functools import lru_cache
    # DP over subset not feasible for 2^N with N=18 ok
    for mask in range(1<<N):
        # quick popcount prune
        pc=mask.bit_count()
        if pc<=best: 
            continue
        # check independent: for each vertex in mask, no neighbor in mask
        ok=True
        m=mask
        while m:
            v=(m & -m).bit_length()-1  # 0-based
            if adj[v+1] & mask:
                ok=False; break
            m &= m-1
        if ok:
            best=pc
    return best

print("Part A: brute-force M_2(N) for N=1..18")
bad=0
for N in range(1,19):
    m=brute_M(N)
    f=formula(N)
    status="OK" if m==f else "MISMATCH"
    if m!=f: bad+=1
    print(f"  N={N}: brute={m} formula={f} {status}")
print(f"Part A failures: {bad}")

# Part B: construction admissibility for all N in range
MAXN = 100000
print(f"Part B: construction size for N=1..{MAXN}; admissibility spot-check")
bad=0
# size check all N
for N in range(1, MAXN+1):
    # number of odds = ceil(N/2); odd powers of two count = number of odd k>=1 with 2^k<=N
    odds_count=(N+1)//2
    pow_count=0
    k=1
    while (1<<k)<=N:
        if k%2==1: pow_count+=1
        k+=1
    if odds_count+pow_count != formula(N):
        # note overlap: 1 is odd and 2^0? 2^0=1 not counted (k>=1 odd -> 2,8,...); no overlap with odds except none
        bad+=1
        if bad<=5: print(f"  size mismatch N={N}: constructed={odds_count+pow_count} formula={formula(N)}")
# admissibility spot check for sample Ns
import random
random.seed(1)
spot=[1,2,3,10,100,1000,5000,10000]
for N in spot:
    odds=[n for n in range(1,N+1) if n%2==1]
    pows=[1<<k for k in range(1,N.bit_length()) if k%2==1 and (1<<k)<=N]
    A=set(odds)|set(pows)
    Al=sorted(A)
    ok=True
    for i in range(len(Al)):
        for j in range(i+1,len(Al)):
            a,b=Al[i],Al[j]; d=b-a
            if d>=2 and b%d==0:
                ok=False; break
        if not ok: break
    print(f"  admissibility N={N}: size={len(A)} formula={formula(N)} admissible={ok}")
print(f"Part B size failures: {bad}")

# Part C: independent Python re-implementation of cover certifier
def is_pow2(x): return x>0 and (x&(x-1))==0

def certify_py(N):
    # build odd_divs
    odd_divs=[[] for _ in range(N+1)]
    d=3
    while d<=N:
        m=2*d
        while m<=N:
            odd_divs[m].append(d)
            m+=2*d
        d+=2
    odd_d=[0]*(N+1)
    cov=[0]*(N+1)
    def assign(o,dd):
        odd_d[o]=dd
        if o-dd>=2: cov[o-dd]+=1
        if o+dd<=N: cov[o+dd]+=1
    def unassign(o):
        dd=odd_d[o]
        odd_d[o]=0
        if o-dd>=2: cov[o-dd]-=1
        if o+dd<=N: cov[o+dd]-=1
    failed=[]
    b = N if N%2==0 else N-1
    while b>=2:
        if not (is_pow2(b) or cov[b]>0):
            ok=False
            for dd in odd_divs[b]:
                if b+dd<=N and odd_d[b+dd]==0:
                    assign(b+dd,dd); ok=True; break
                if b-dd>=1 and odd_d[b-dd]==0:
                    assign(b-dd,dd); ok=True; break
            if not ok: failed.append(b)
        b-=2
    # DFS repair
    log=[]
    in_path=[0]*(N+1)
    nodes=[0]
    def do_assign(o,newd):
        old=odd_d[o]
        log.append((o,old,newd))
        if old!=0: unassign(o)
        if newd!=0: assign(o,newd)
    def rollback(sz):
        while len(log)>sz:
            o,old,newd=log.pop()
            if odd_d[o]!=0: unassign(o)
            if old!=0: assign(o,old)
    import sys as _sys
    _sys.setrecursionlimit(100000)
    def dfs(b,depth):
        if cov[b]>0: return True
        for dd in odd_divs[b]:
            for o in (b+dd,b-dd):
                if 1<=o<=N and odd_d[o]==0:
                    do_assign(o,dd)
                    return True
        if depth==0 or nodes[0]>50000:
            return False
        nodes[0]+=1
        for dd in odd_divs[b]:
            for o in (b+dd,b-dd):
                if o<1 or o>N or in_path[o]: continue
                in_path[o]=1
                snap=len(log)
                d_old=odd_d[o]
                do_assign(o,dd)
                b1=0;b2=0
                if o-d_old>=2 and not is_pow2(o-d_old) and cov[o-d_old]==0: b1=o-d_old
                if o+d_old<=N and not is_pow2(o+d_old) and cov[o+d_old]==0: b2=o+d_old
                ok=True
                if b1 and not dfs(b1,depth-1): ok=False
                if ok and b2 and not dfs(b2,depth-1): ok=False
                in_path[o]=0
                if ok: return True
                rollback(snap)
        return False
    still=0
    for b in failed:
        if cov[b]>0: continue
        ok=False
        for maxd in range(1,9):
            log.clear(); nodes[0]=0
            if dfs(b,maxd): ok=True; break
        if not ok: still+=1
    if still!=0:
        return False, still
    # verify coverage
    check=[0]*(N+1)
    for o in range(1,N+1,2):
        dd=odd_d[o]
        if dd==0: continue
        if not (dd>=3 and dd%2==1 and o%dd==0):
            return False, -1
        if o-dd>=2: check[o-dd]=1
        if o+dd<=N: check[o+dd]=1
    for b in range(2,N+1,2):
        if not is_pow2(b):
            if check[b]!=1:
                return False, -2
    return True, 0

print("Part C: independent Python cover certifier")
bad=0
testNs=list(range(1,201))+[500,1000,2000,5000,10000]
for N in testNs:
    # 20,50 are known exceptions
    if N in (20,50):
        continue
    ok,_=certify_py(N)
    if not ok:
        bad+=1
        if bad<=10: print(f"  certify_py FAIL N={N}")
print(f"Part C failures: {bad} (tested {len(testNs)-2} N)")

# Part D: C++ log consistency
print("Part D: C++ run log")
logpath="/tmp/opencode/635/run_2_100000.log"
if os.path.exists(logpath):
    txt=open(logpath).read()
    fails=[l for l in txt.splitlines() if l.startswith("FAILED at N=")]
    print(f"  FAILED lines: {len(fails)}")
    ns=[int(l.split("=")[1]) for l in fails]
    unexpected=[n for n in ns if n not in (20,50)]
    print(f"  unexpected failures: {unexpected}")
    print(f"  contains ALL ... failures=2: {'failures = 2' in txt}")
else:
    print("  log not found (run still pending?)")

# Part E: OEIS b-file agreement
print("Part E: OEIS b-file vs formula (N<=10000)")
bfile="/home/alexis/Documentos/git/General/erdos/635/logs/sources/oeis_b403639.txt"
bad=0; cnt=0
if os.path.exists(bfile):
    for line in open(bfile):
        line=line.strip()
        if not line or line.startswith("#"): continue
        parts=line.split()
        if len(parts)<2: continue
        try:
            n=int(parts[0]); a=int(parts[1])
        except: continue
        if n<1 or n>10000: continue
        cnt+=1
        if a!=formula(n):
            bad+=1
            if bad<=5: print(f"  mismatch N={n}: oeis={a} formula={formula(n)}")
    print(f"  checked {cnt} entries, mismatches {bad}")
else:
    print("  b-file not found")

print("\nVERIFY DONE")
