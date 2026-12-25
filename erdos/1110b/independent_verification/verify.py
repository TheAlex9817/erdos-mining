#!/usr/bin/env python3
"""Independent verification for A401291 extension.

Checks:
1. Prefix n=1..10000 against OEIS b-file (0 mismatches).
2. Every witness: parts 3-smooth, pairwise divisibility-incomparable, sum=n, min=a.
3. Minimality for checkpoint n: no representation with smallest part > a(n).
"""
import json, sys, os

def smooth_set(limit):
    res=set()
    a=1
    while a<=limit:
        b=a
        while b<=limit:
            res.add(b); b*=3
        a*=2
    return res

def is_smooth(x, S):
    return x in S

def incomparable(x,y):
    return not (y%x==0 or x%y==0)

def verify_witness(n, a, w, S):
    errs=[]
    if not w or min(w)!=a:
        errs.append("min!=a")
    if sum(w)!=n:
        errs.append(f"sum {sum(w)} != {n}")
    for p in w:
        if p not in S or p>n:
            errs.append(f"non-smooth {p}")
    for i in range(len(w)):
        for j in range(i+1,len(w)):
            if not incomparable(w[i],w[j]):
                errs.append(f"comparable {w[i]} {w[j]}")
    # distinct
    if len(set(w))!=len(w):
        errs.append("duplicate parts")
    return errs

def feasible_min(n, m, S_list):
    # independent check: exists representation with min >= m (i.e. all parts >= m) including at least one =? 
    # For minimality we need min > a, so check if any representation with all parts >= m (m = next smooth > a)
    # min will be >= m automatically if all parts >= m; so feasible implies min>=m>a.
    parts=[p for p in S_list if p>=m and p<=n]
    # subset sum antichain, no min constraint beyond >=m
    # DFS
    import sys as _s
    _s.setrecursionlimit(1000000)
    # try all subsets (antichain)
    # We'll do recursion over parts sorted
    parts_sorted=sorted(parts)
    L=len(parts_sorted)
    def dfs(i, rem, chosen):
        if rem==0:
            return True
        if i>=L: return False
        if parts_sorted[i]<=rem:
            ok=True
            for c in chosen:
                if not incomparable(parts_sorted[i], c):
                    ok=False;break
            if ok:
                chosen.append(parts_sorted[i])
                if dfs(i+1, rem-parts_sorted[i], chosen): return True
                chosen.pop()
        if dfs(i+1, rem, chosen): return True
        return False
    return dfs(0, n, [])

def main():
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    resdir = os.path.join(base, "results")
    # b-file path
    bfile = None
    for fn in os.listdir(resdir):
        if fn.startswith("oeis_A401291_bfile"):
            bfile = os.path.join(resdir, fn)
    # allow arg
    if len(sys.argv)>1:
        bfile = sys.argv[1]
    wfile = os.path.join(resdir, "witnesses.jsonl")
    if len(sys.argv)>2:
        wfile = sys.argv[2]

    # 1. prefix check
    if bfile and os.path.exists(bfile):
        b={}
        with open(bfile) as f:
            for line in f:
                line=line.strip()
                if not line: continue
                n,v=line.split()
                b[int(n)]=int(v)
        # read computed prefix from witnesses? We'll check a_values if exists
        afile = os.path.join(resdir, "a_values.tsv")
        mism=0; checked=0
        if os.path.exists(afile):
            with open(afile) as f:
                for line in f:
                    line=line.strip()
                    if not line: continue
                    n,a=line.split()
                    n=int(n); a=int(a)
                    if n in b:
                        checked+=1
                        if a!=b[n]:
                            mism+=1
                            if mism<=20: print("PREFIX MISMATCH", n, a, b[n])
        print(f"Prefix checked {checked} terms, mismatches {mism}")
    else:
        print("No b-file found; skip prefix")

    # 2. witness checks
    S=smooth_set(200000)
    total=0; bad=0
    samples=[]
    with open(wfile) as f:
        for line in f:
            line=line.strip()
            if not line: continue
            o=json.loads(line)
            n=o["n"]; a=o["a"]; w=o["witness"]
            total+=1
            errs=verify_witness(n,a,w,S)
            if errs:
                bad+=1
                if bad<=20: print("BAD WITNESS", n, errs)
            # collect checkpoints every 5000
            if n % 5000 == 0:
                samples.append((n,a))
    print(f"Witnesses checked {total}, bad {bad}")

    # 3. minimality for checkpoints (every 5000 + boundary cases)
    S_list=sorted(S)
    boundary = {1, 2, 100000, 100001, 199999, 200000}
    cp_set = set(n for n,a in samples) | boundary
    cps = sorted(n for n in cp_set if 1 <= n <= 200000)
    # map n->a
    amap = {}
    with open(wfile) as f:
        for line in f:
            line=line.strip()
            if not line: continue
            o=json.loads(line)
            amap[o["n"]]=o["a"]
    min_bad=0; trivial=0
    for n in cps:
        a=amap.get(n)
        if a is None: 
            print("MISSING a for", n); continue
        nxt=None
        for p in S_list:
            if p>a:
                nxt=p; break
        if nxt is None or nxt>n:
            trivial+=1
            print(f"minimality trivial n={n} a={a} (no larger smooth <=n)")
            continue
        feas = feasible_min(n, nxt, S_list)
        if feas:
            min_bad+=1
            print("MINIMALITY FAIL", n, a, nxt)
        else:
            print(f"minimality ok n={n} a={a} (no repr with min>{a})")
    print(f"Minimality checkpoints {len(cps)}, failures {min_bad}, trivial {trivial}")

if __name__=="__main__":
    main()
