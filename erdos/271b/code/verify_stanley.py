#!/usr/bin/env python3
"""Independent verification of S(0,4) generated terms.

Two checks:
1. 3-freeness: no three terms form nonconstant 3-AP.
2. Greedy completeness: every integer in [5, a_N] not in the set is "covered",
   i.e. there exist two set elements u<v with 2*v - x in set? Equivalent: x is forbidden.
   We check a sample range and full for small N.
"""
import sys, math, hashlib

def load(path):
    terms=[]
    idx=[]
    for line in open(path):
        i,v=line.split()
        terms.append(int(v)); idx.append(int(i))
    return idx, terms

def check_3free(terms):
    s=set(terms)
    n=len(terms)
    # check all triples i<j<k
    for i in range(n):
        for j in range(i+1,n):
            # third = 2*terms[j]-terms[i]
            third=2*terms[j]-terms[i]
            if third in s and third>terms[j]:
                return (terms[i],terms[j],third)
    return None

def main():
    path=sys.argv[1]
    idx,terms=load(path)
    N=len(terms)
    print("loaded", N, "terms; last", terms[-1])
    # index contiguity
    assert idx==list(range(N)), "index not 0..N-1"
    assert terms==sorted(set(terms)), "not sorted unique"
    # 3-free full (O(N^2) set lookups) - do for N up to ~20000
    if N<=20000:
        bad=check_3free(terms)
        print("3-free full check:", "PASS" if bad is None else f"FAIL {bad}")
    else:
        # spot check first 20000
        bad=check_3free(terms[:20000])
        print("3-free spot (first 20000):", "PASS" if bad is None else f"FAIL {bad}")
    # greedy completeness for first M
    M=min(N, 5000)
    s=set(terms[:M])
    last=terms[M-1]
    # every integer from 5 to last not in s must be covered by some pair
    covered=0; total_omitted=0; uncovered=[]
    for x in range(5, last+1):
        if x in s: continue
        total_omitted+=1
        ok=False
        for v in terms:
            if v>=x: break
            # need u = 2v - x in set, u<v (and u>=0)
            u=2*v-x
            if u in s and u < v:
                ok=True; break
        if ok:
            covered+=1
        else:
            uncovered.append(x)
            if len(uncovered)<=10: pass
    print(f"greedy completeness up to index {M-1} (last={last}): omitted={total_omitted} covered={covered} uncovered={len(uncovered)}")
    if uncovered: print("first uncovered:", uncovered[:10])
    # hash
    import struct
    h=hashlib.sha256()
    for t in terms:
        h.update(struct.pack('<Q', t))
    print("SHA256(le64):", h.hexdigest())
    # checkpoints
    for j in [1999,2000,4999,5000,9999,10000,19999,20000,49999,50000,99999,100000,199999,200000,399999,400000]:
        if j < N:
            aj=terms[j]
            import math
            q=aj*math.log(j)/ (j*j) if j>0 else float('nan')
            print(f"j={j} a_j={aj} q_j={q:.12f}")

if __name__=="__main__":
    main()
