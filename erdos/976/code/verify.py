#!/usr/bin/env python3
import csv, math, random, sys

def is_prime(n):
    if n<2: return False
    for p in (2,3,5,7,11,13,17,19,23,29,31,37):
        if n%p==0: return n==p
    d=n-1; s=0
    while d%2==0: d//=2; s+=1
    for a in (2,3,5,7,11,13,17):
        if a%n==0: continue
        x=pow(a,d,n)
        if x==1 or x==n-1: continue
        comp=True
        for _ in range(s-1):
            x=x*x%n
            if x==n-1: comp=False; break
        if comp: return False
    return True

def factor_largest(n):
    largest=1
    d=2
    while d*d<=n:
        while n%d==0:
            largest=max(largest,d); n//=d
        d+=1 if d==2 else 2
    if n>1: largest=max(largest,n)
    return largest

def main():
    N=int(sys.argv[1]) if len(sys.argv)>1 else 2000
    best=0
    recs=[]
    for m in range(1,N+1):
        v=m*m+1
        lp=factor_largest(v)
        if lp>best:
            best=lp
            recs.append((m,lp))
    our=[]
    try:
        with open("records.csv") as f:
            r=csv.reader(f); next(r)
            for row in r:
                m=int(row[0]); p=int(row[1])
                if m<=N: our.append((m,p))
    except FileNotFoundError:
        pass
    print("naive records count:", len(recs))
    print("our records count (<=N):", len(our))
    if our:
        if recs==our:
            print("RECORDS MATCH for N<=",N)
        else:
            for i,(a,b) in enumerate(zip(recs,our)):
                if a!=b:
                    print("FIRST DIFF at idx",i,"naive",a,"ours",b); break
            if len(recs)!=len(our):
                print("length mismatch", len(recs), len(our))
    print("F(N) naive =", best)
    bad=[p for (_,p) in recs if not is_prime(p)]
    print("non-prime record primes:", len(bad))
    for m,p in recs[:5]+recs[-5:]:
        assert (m*m+1)%p==0, (m,p)
    print("sample divisibility ok")
    random.seed(42)
    for _ in range(200):
        m=random.randint(1,N)
        v=m*m+1
        lp=factor_largest(v)
        assert is_prime(lp)
    print("random sample primality ok")

if __name__=="__main__":
    main()
