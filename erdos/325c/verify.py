#!/usr/bin/env python3
import os, subprocess, sys, re
BASE=os.path.dirname(os.path.abspath(__file__))
def parse(path):
    d={}
    with open(path) as f:
        for line in f:
            m=re.match(r'X=(\d+) count=(\d+)',line.strip())
            if m: d[int(m.group(1))]=int(m.group(2))
    return d
for k in [3,4,5]:
    ref=parse(os.path.join(BASE,'results',f'reference_325b_counts_k{k}.txt'))
    new=parse(os.path.join(BASE,'results',f'counts_k{k}_2e9.txt'))
    print('k',k,'ref checkpoints',len(ref),'new checkpoints',len(new),'last',sorted(new.items())[-1])
    mism=0
    for x,v in ref.items():
        if new.get(x)!=v:
            mism+=1; print('PREFIX MISMATCH',k,x,new.get(x),v)
    assert mism==0, mism
    assert 2000000000 in new
    # monotone counts
    xs=sorted(new)
    for a,b in zip(xs,xs[1:]):
        assert new[b]>=new[a]
    rc=subprocess.call([sys.executable,os.path.join(BASE,'code','verify_sample_fast.py'),str(k),os.path.join(BASE,'results',f'samples_k{k}_2e9.txt'),'2000000000'])
    assert rc==0
    if k==3:
        # independent small prefix implementation
        out=subprocess.check_output([sys.executable,os.path.join(BASE,'code','verify_independent.py'),'3','100000'],text=True)
        last=[l for l in out.splitlines() if l.startswith('k=3 X=100000 ')][0]
        print('independent small',last)
print('ALL CHECKS PASSED')
