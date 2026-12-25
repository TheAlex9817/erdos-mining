import math, json, os
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
RESULTS=ROOT/'results'
NMAX=5000
LIMIT=2*NMAX

# Independent method 1: segmented sieve for omega distinct primes
# Build list of primes up to sqrt(LIMIT)
def primes_up_to(m):
    sieve=bytearray([1])*(m+1)
    # simple
    is_p=[True]*(m+1)
    is_p[0]=is_p[1]=False
    for i in range(2,int(m**0.5)+1):
        if is_p[i]:
            for j in range(i*i,m+1,i):
                is_p[j]=False
    return [i for i in range(2,m+1) if is_p[i]]

small_primes=primes_up_to(int(LIMIT**0.5)+1)

# segmented omega
omega_seg=[0]*(LIMIT+1)
# handle 0,1
for p in small_primes:
    # mark multiples
    start=( (2 + p - 1)//p )*p
    # but need all multiples >= p*p? For distinct omega, for each prime p, increment omega for multiples of p in [2,LIMIT]
    # do in segments to be "segmented"
    seg_size=1000
    for lo in range(2, LIMIT+1, seg_size):
        hi=min(lo+seg_size-1, LIMIT)
        # for this prime, find first multiple in [lo,hi]
        first = ((lo + p - 1)//p)*p
        if first < p*p and first < p*2:
            # ensure start at least 2p? Actually multiples include p itself; omega(p)=1 handled by initial? We'll handle primes separately.
            first = max(first, p)  # p's multiple p counts itself
        # simpler: first multiple >= lo
        first = ((lo + p - 1)//p)*p
        if first < lo:
            first += p
        for k in range(first, hi+1, p):
            omega_seg[k]+=1
# primes > sqrt(LIMIT) have at most one prime factor > sqrt; numbers with such factor: omega includes it.
# For k whose remaining cofactor after dividing small primes >1, that's one distinct prime > sqrt.
# Count via: for each k, if after removing small prime factors >1 remains, add 1.
# Compute residual
residual=list(range(LIMIT+1))
for p in small_primes:
    for multiple in range(p, LIMIT+1, p):
        while residual[multiple] % p == 0:
            residual[multiple]//=p
for k in range(2,LIMIT+1):
    if residual[k]>1:
        omega_seg[k]+=1
# verify omega_seg matches a direct factorization for sample
def omega_factor(n):
    d=2; factors=set()
    while d*d<=n:
        while n%d==0:
            factors.add(d); n//=d
        d+=1 if d==2 else 2
    if n>1: factors.add(n)
    return len(factors)

maxdiff=0
for k in range(2,LIMIT+1):
    if omega_seg[k]!=omega_factor(k):
        maxdiff+=1
        if maxdiff<5: print("SEG MISMATCH", k, omega_seg[k], omega_factor(k))
print("segmented sieve mismatches vs factorization:", maxdiff)

# Now verify checkpoints
import random
checkpoints=[102,200,500,1000,2500,5000]
# primary linear sieve omega for comparison
omega_lin=[0]*(LIMIT+1)
spf=[0]*(LIMIT+1); primes=[]
for i in range(2,LIMIT+1):
    if spf[i]==0:
        spf[i]=i; primes.append(i); omega_lin[i]=1
    for p in primes:
        if p>spf[i] or i*p>LIMIT: break
        spf[i*p]=p
        omega_lin[i*p]=omega_lin[i] if p==spf[i] else omega_lin[i]+1

def thr(k): return math.log(math.log(k))
def good_seg(k): return omega_seg[k]>thr(k)
def good_lin(k): return omega_lin[k]>thr(k)

for n in checkpoints:
    # linear
    bestl=0; curl=0
    for k in range(n,2*n+1):
        if good_lin(k): curl+=1; bestl=max(bestl,curl)
        else: curl=0
    # seg
    bests=0; curs=0
    for k in range(n,2*n+1):
        if good_seg(k): curs+=1; bests=max(bests,curs)
        else: curs=0
    print(f"checkpoint n={n}: linear={bestl} segmented={bests} match={bestl==bests}")

# factor individual witness runs and boundaries
witnesses=json.load(open(RESULTS/'witnesses.json'))
# pick a few witnesses: max run at 680, plus first/last new, plus boundaries around 1618
sample_ns=[102,105,680,1000,1618,2500,5000]
report=[]
for n in sample_ns:
    w=[x for x in witnesses if x["n"]==n][0]
    ws=w["witness_start"]; we=w["witness_end"]
    # factor each k in run
    run_factors={}
    for k in range(ws, we+1):
        run_factors[k]=omega_factor(k)
    # boundary values just outside
    bleft=omega_factor(ws-1) if ws-1>=2 else None
    bright=omega_factor(we+1) if we+1<=2*n else None
    report.append({"n":n,"a":w["a"],"run":[ws,we],
                   "run_omega_factorization":run_factors,
                   "left_boundary_omega":bleft,"right_boundary_omega":bright,
                   "thr_left":thr(ws-1) if ws-1>=2 else None,
                   "thr_right":thr(we+1) if we+1<=2*n else None})
with open(RESULTS/'independent_witness_check.json','w') as f:
    json.dump(report,f,indent=2)
print("sample witness factorization done")
# boundary ambiguity global min diff using factorization omega
mindiff=1e9; mink=None
for k in range(2,LIMIT+1):
    diff=abs(omega_factor(k)-thr(k))
    if diff<mindiff:
        mindiff=diff; mink=k
print("min boundary diff (factorization):", mindiff, "at k=", mink)