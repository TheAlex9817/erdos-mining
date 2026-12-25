import sys,time,json
from collections import defaultdict
from itertools import combinations

def build_clauses(n):
    pairs=defaultdict(list)
    for a in range(1,n+1):
        for b in range(a+1,n+1): pairs[a*b].append((a,b))
    clauses=set()
    for m,ps in pairs.items():
        if len(ps)>=3:
            for tri in combinations(ps,3):
                clauses.add(tuple(sorted(v for p in tri for v in p)))
    return sorted(clauses)

def greedy_hitting(n):
    t0=time.time()
    clauses=build_clauses(n)
    vars_used=sorted(set(v for c in clauses for v in c))
    idx={v:i for i,v in enumerate(vars_used)}
    cov=[0]*len(vars_used)
    for j,c in enumerate(clauses):
        bit=1<<j
        for v in c: cov[idx[v]] |= bit
    U=(1<<len(clauses))-1
    D=[]
    covered_bits=[0]*len(vars_used)
    while U:
        best=-1; bestc=-1
        for i in range(len(vars_used)):
            if i in D: continue
            c=(cov[i] & U).bit_count()
            if c>bestc: bestc=c; best=i
        if bestc<=0: raise RuntimeError('uncovered left')
        D.append(best); U &= ~cov[best]
    Dset={vars_used[i] for i in D}
    # prune redundant (try remove each)
    changed=True
    while changed:
        changed=False
        for v in list(Dset):
            # check if any clause containing v is not hit by Dset\{v}
            Dset2=Dset-{v}
            # compute coverage mask of Dset2? expensive; check clauses
            ok=False
            for c in clauses:
                if v in c and not any(x in Dset2 for x in c):
                    ok=True; break
            if not ok:
                Dset.remove(v); changed=True
    A=[i for i in range(1,n+1) if i not in Dset]
    return A, len(clauses), time.time()-t0

def check_valid(n,A):
    from collections import Counter
    A=sorted(A)
    cnt=Counter()
    for i,a in enumerate(A):
        for b in A[i+1:]:
            cnt[a*b]+=1
    bad=[(m,c) for m,c in cnt.items() if c>2]
    return len(bad)==0, (bad[:3] if bad else [])

if __name__=='__main__':
    n=int(sys.argv[1])
    A,nc,dt=greedy_hitting(n)
    ok,bad=check_valid(n,A)
    print('n',n,'clauses',nc,'|A|',len(A),'valid',ok,bad,'time',round(dt,2))
    if len(sys.argv)>2:
        json.dump({'n':n,'size':len(A),'A':A,'valid':ok},open(sys.argv[2],'w'))
