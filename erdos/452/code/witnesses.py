import math, json, os
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
RESULTS=ROOT/'results'
RESULTS.mkdir(parents=True, exist_ok=True)
NMAX=5000
LIMIT=2*NMAX

# omega via linear sieve (primary) already; recompute witnesses
omega=[0]*(LIMIT+1)
spf=[0]*(LIMIT+1)
primes=[]
for i in range(2, LIMIT+1):
    if spf[i]==0:
        spf[i]=i; primes.append(i); omega[i]=1
    for p in primes:
        if p>spf[i] or i*p>LIMIT: break
        spf[i*p]=p
        omega[i*p]=omega[i] if p==spf[i] else omega[i]+1

def thr(k): return math.log(math.log(k))
def good(k): return omega[k]>thr(k)

# compute all maximal runs per n and store first witness of max length
witnesses=[]
for n in range(2, NMAX+1):
    best=0; cur=0; start=None; best_start=None
    for k in range(n, 2*n+1):
        if good(k):
            if cur==0: start=k
            cur+=1
            if cur>best:
                best=cur; best_start=start
        else:
            cur=0; start=None
    witnesses.append({"n":n,"a":best,"witness_start":best_start,"witness_end":best_start+best-1 if best_start else None})


with open(RESULTS/'witnesses.json','w') as f:
    json.dump(witnesses, f)
# csv compact
with open(RESULTS/'a_values_102_5000.csv','w') as f:
    f.write("n,a_n\n")
    for w in witnesses:
        if w["n"]>=102:
            f.write(f"{w['n']},{w['a']}\n")
print("witnesses saved", len(witnesses))
# stats
from collections import Counter
print("max a:", max(w["a"] for w in witnesses))
print("n with max:", [w["n"] for w in witnesses if w["a"]==max(x["a"] for x in witnesses)][:5])