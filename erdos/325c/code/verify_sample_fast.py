#!/usr/bin/env python3
import sys, math

def main():
    k=int(sys.argv[1]); sample_path=sys.argv[2]; X=int(sys.argv[3])
    maxc=0
    while (maxc+1)**k <= X: maxc+=1
    pw=[i**k for i in range(maxc+1)]
    pset={v:i for i,v in enumerate(pw)}
    nums=[int(l) for l in open(sample_path) if l.strip()]
    bad=0
    for n in nums:
        found=None
        for a in range(maxc+1):
            pa=pw[a]
            if pa>n: break
            rem1=n-pa
            for b in range(a,maxc+1):
                pb=pw[b]
                if pb>rem1: break
                rem=rem1-pb
                c=pset.get(rem)
                if c is not None and c>=b:
                    found=(a,b,c); break
            if found: break
        if not found or sum(x**k for x in found)!=n:
            bad+=1
            if bad<=5: print('FAIL',k,n,found)
    print(f'k={k} samples={len(nums)} bad={bad}')
    return 1 if bad else 0
if __name__=='__main__':
    sys.exit(main())
