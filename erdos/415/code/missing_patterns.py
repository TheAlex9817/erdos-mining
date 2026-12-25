#!/usr/bin/env python3
import json, itertools, os, sys

N=int(sys.argv[1]) if len(sys.argv)>1 else 1000000
base='results'
m=json.load(open(os.path.join(base, f'firstocc_N{N}.json')))

def weak_patterns(k):
    res=[]
    for seq in itertools.product(range(k), repeat=k):
        if not seq: 
            res.append(seq); continue
        mx=max(seq)
        if set(seq)==set(range(mx+1)):
            res.append(seq)
    return res

for conv in ['strict','weak']:
    print('===',conv,'N=',N)
    for k in [4,5]:
        seen=set(tuple(int(x) for x in key.split(',')) for key in m[conv][str(k)].keys())
        if conv=='strict':
            allp=list(itertools.permutations(range(k)))
        else:
            allp=weak_patterns(k)
        missing=[p for p in allp if p not in seen]
        print(f'k={k}: total={len(allp)} seen={len(seen)} missing={len(missing)}')
        print('missing patterns:')
        for p in sorted(missing):
