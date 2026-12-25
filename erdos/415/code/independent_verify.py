#!/usr/bin/env python3
import json, math, os, sys

def direct_phi(n):
    # Euler phi via trial division
    result=n
    x=n
    d=2
    while d*d<=x:
        if x%d==0:
            while x%d==0:
                x//=d
            result-=result//d
        d+=1 if d==2 else 2
    if x>1:
        result-=result//x
    return result

def sieve_phi(N):
    phi=list(range(N+1))
    for i in range(2,N+1):
        if phi[i]==i:
            for j in range(i,N+1,i):
                phi[j]-=phi[j]//i
    return phi

def strict_pattern(vals):
    if len(set(vals))!=len(vals):
        return None
    r={v:i for i,v in enumerate(sorted(vals))}
    return tuple(r[v] for v in vals)

def weak_pattern(vals):
    r={v:i for i,v in enumerate(sorted(set(vals)))}
    return tuple(r[v] for v in vals)

def main():
    N=int(sys.argv[1]) if len(sys.argv)>1 else 2000
    direct=[0]+[direct_phi(i) for i in range(1,N+1)]
    sieved=sieve_phi(N)
    # check phi values
    mism=[i for i in range(1,N+1) if direct[i]!=sieved[i]]
    # compute F(n) strict/weak via direct phi windows (m>=1 => values phi[2..n])
    totals_strict={1:1,2:2,3:6,4:24}
    # weak totals for k<=3 enough
    import itertools
    def weak_all(k):
        return [s for s in itertools.product(range(k),repeat=k) if not s or set(s)==set(range(max(s)+1))]
    totals_weak={1:1,2:3,3:13,4:75}
    seen_s={k:set() for k in totals_strict}
    seen_w={k:set() for k in totals_weak}
    first_s={k:None for k in totals_strict}
    first_w={k:None for k in totals_weak}
    fcur_s=1; fcur_w=1
    changes_s=[]; changes_w=[]
    for i in range(2,N+1):
        for k in totals_strict:
            start=i-k+1
            if start<2: continue
            vals=direct[start:i+1]
            ps=strict_pattern(vals)
            if ps is not None and ps not in seen_s[k]:
                seen_s[k].add(ps)
                if first_s[k] is None and len(seen_s[k])==totals_strict[k]:
                    first_s[k]=i
            pw=weak_pattern(vals)
            if pw not in seen_w[k]:
                seen_w[k].add(pw)
                if first_w[k] is None and len(seen_w[k])==totals_weak[k]:
                    first_w[k]=i
        fs=max(k for k in totals_strict if len(seen_s[k])==totals_strict[k])
        fw=max(k for k in totals_weak if len(seen_w[k])==totals_weak[k])
        if fs!=fcur_s:
            changes_s.append({'n':i,'F':fs}); fcur_s=fs
        if fw!=fcur_w:
            changes_w.append({'n':i,'F':fw}); fcur_w=fw
    result={
        'N':N,
        'phi_mismatches':len(mism),
        'first_phi_mismatch':mism[:10],
        'first_reach_strict':first_s,
        'first_reach_weak':first_w,
        'F_strict_final':fcur_s,
        'F_weak_final':fcur_w,
        'F_changes_strict':changes_s,
        'F_changes_weak':changes_w,
        'seen_strict':{str(k):len(seen_s[k]) for k in totals_strict},
        'seen_weak':{str(k):len(seen_w[k]) for k in totals_weak},
    }
    out=os.path.join('results', f'independent_verify_N{N}.json')
    os.makedirs('results',exist_ok=True)
    with open(out,'w') as f:
        json.dump(result,f,indent=2)
    print(json.dumps(result,indent=2))

if __name__=='__main__':
    main()
