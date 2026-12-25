import math, time, json, os, tempfile
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
SCRATCH=Path(os.environ.get('SCRATCH_DIR') or tempfile.mkdtemp(prefix='erdos452_'))
SCRATCH.mkdir(parents=True, exist_ok=True)
RESULTS=ROOT/'results'
RESULTS.mkdir(parents=True, exist_ok=True)
NMAX=5000
LIMIT=2*NMAX

# linear sieve for omega (distinct prime factors)
omega=[0]*(LIMIT+1)
spf=[0]*(LIMIT+1)  # smallest prime factor
primes=[]
for i in range(2, LIMIT+1):
    if spf[i]==0:
        spf[i]=i
        primes.append(i)
        omega[i]=1
    for p in primes:
        if p>spf[i] or i*p>LIMIT:
            break
        spf[i*p]=p
        if p==spf[i]:
            omega[i*p]=omega[i]  # p already divides i
        else:
            omega[i*p]=omega[i]+1

# verify omega small
def omega_factor(n):
    # independent factorization
    d=2; factors=set()
    while d*d<=n:
        while n%d==0:
            factors.add(d)
            n//=d
        d+=1 if d==2 else 2
    if n>1: factors.add(n)
    return len(factors)

# check
for n in [2,3,4,12,30,100]:
    assert omega[n]==omega_factor(n), (n,omega[n],omega_factor(n))

# threshold
def thr(k):
    return math.log(math.log(k))

def good(k):
    return omega[k] > thr(k)

# scan
results=[]
min_diff=1e9
min_diff_k=None
for n in range(2, NMAX+1):
    # scan [n,2n]
    best=0; cur=0
    for k in range(n, 2*n+1):
        if good(k):
            cur+=1
            if cur>best: best=cur
        else:
            cur=0
    results.append((n,best))

# boundary ambiguity check
for k in range(2, LIMIT+1):
    diff=abs(omega[k]-thr(k))
    if diff<min_diff:
        min_diff=diff; min_diff_k=k
print("min diff:", min_diff, "at k=", min_diff_k, "omega=", omega[min_diff_k], "thr=", thr(min_diff_k))

# prefix check against b-file is performed by tests/prefix_check.py (b-file stored outside repo).
# Save results
with open(SCRATCH/'a_values_2_5000.txt','w') as f:
    for n,b in results:
        f.write(f"{n} {b}\n")
# new range
new=[(n,b) for n,b in results if n>=102]
print("n=102..110:", new[:9])
print("max a in new range:", max(b for _,b in new))
print("last 5:", new[-5:])
# distribution
from collections import Counter
print("value counts new:", Counter(b for _,b in new))
# save json summary
summary={
  "NMAX": NMAX,
  "min_boundary_diff": min_diff,
  "min_boundary_k": min_diff_k,
  "new_range_start": 102,
  "new_range_end": NMAX,
  "new_values_first10": new[:10],
  "new_values_last10": new[-10:],
}
with open(SCRATCH/'summary.json','w') as f:
    json.dump(summary,f,indent=2)
print("done")
