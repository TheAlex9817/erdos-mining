#!/usr/bin/env python3
import argparse, time, os

def enumerate_subsets(L, n_min, n_max):
    full = 1 << L
    # precompute for each bit position i (d=i+1): term_num = d<< (L-d), term_den = 1<<(L-d)
    pos_num=[0]*L
    pos_den=[0]*L
    for i in range(L):
        d=i+1
        pos_num[i]=d*(1<<(L-d))
        pos_den[i]=1<<(L-d)
    results={}
    t0=time.time()
    for mask in range((1<<L)):
        pc=mask.bit_count()
        if pc<2: continue
        num=0; den=full
        m=mask
        i=0
        while m:
            if m&1:
                num+=pos_num[i]
                den-=pos_den[i]
            m>>=1; i+=1
        if den<=0: continue
        if num % den != 0: continue
        n=num//den
        if n<n_min or n>n_max: continue
        if n not in results:
            # reconstruct D
            D=[i+1 for i in range(L) if (mask>>i)&1]
            results[n]=D
    return results,time.time()-t0

if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--L",type=int,default=20)
    ap.add_argument("--nmin",type=int,default=1)
    ap.add_argument("--nmax",type=int,default=100000)
    ap.add_argument("--out",required=True)
    args=ap.parse_args()
    res,t=enumerate_subsets(args.L,args.nmin,args.nmax)
    print("L",args.L,"found",len(res),"time",round(t,2))
    missing=[n for n in range(args.nmin,min(args.nmax+1,201)) if n not in res]
    print("missing <=200 count",len(missing),"first",missing[:40])
    os.makedirs(os.path.dirname(args.out),exist_ok=True)
    with open(args.out,"w") as f:
        for n in sorted(res):
            f.write(f"{n}\t{','.join(map(str,res[n]))}\n")
PY