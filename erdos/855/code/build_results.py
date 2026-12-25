#!/usr/bin/env python3
"""Build witnesses.tsv and a023193_2331_10000.tsv from a local directory of
Sutherland/Engelsma admissible tuple files named admissible_<k>_<diameter>.txt.
Requires no network. Usage: build_results.py <tuple_dir> <out_dir>"""
import os, re, sys, glob

def main():
    tdir = sys.argv[1] if len(sys.argv)>1 else '/tmp/opencode/855/tuples'
    odir = sys.argv[2] if len(sys.argv)>2 else 'results'
    best={}
    for path in glob.glob(os.path.join(tdir,'admissible_*.txt')):
        m=re.search(r'admissible_(\d+)_(\d+)\.txt$', path)
        if not m: continue
        k=int(m.group(1)); d=int(m.group(2))
        if 342<=k<=1246:
            if k not in best or d<best[k][0]:
                best[k]=(d,path)
    assert sorted(best)==list(range(342,1247)), (len(best), sorted(best)[:3], sorted(best)[-3:])
    wit_path=os.path.join(odir,'witnesses.tsv')
    widths={}
    with open(wit_path,'w') as f:
        f.write('k\tdiameter\twidth\tsource_file\ttuple\n')
        for k in range(342,1247):
            d,path=best[k]
            nums=[int(x) for x in open(path).read().split()]
            assert len(nums)==k and nums[0]==0 and nums[-1]==d
            assert all(nums[i]<nums[i+1] for i in range(k-1))
            assert all(x%2==0 for x in nums)
            widths[k]=d+1
            f.write(f"{k}\t{d}\t{d+1}\t{os.path.basename(path)}\t{','.join(map(str,nums))}\n")
    # lower-bound table
    tbl=os.path.join(odir,'a023193_2331_10000.tsv')
    step=sorted((widths[k],k) for k in widths)
    with open(tbl,'w') as f:
        f.write('n\tvalue\tstatus\twitness_k\twitness_diameter\twitness_width\n')
        for n in range(2331,10001):
            val=342
            # largest k with width<=n
            # binary search over k works since widths increase in k (verified by verify.py)
            lo,hi=342,1246
            while lo<hi:
                mid=(lo+hi+1)//2
                if widths[mid]<=n: lo=mid
                else: hi=mid-1
            val=lo
            d=widths[val]-1
            status='exact' if n==2331 else 'lower_bound'
            f.write(f"{n}\t{val}\t{status}\t{val}\t{d}\t{widths[val]}\n")
    print('wrote', wit_path, tbl, 'witnesses', len(widths))

if __name__=='__main__': main()
