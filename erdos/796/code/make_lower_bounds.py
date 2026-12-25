import json,time
from greedy_lb import greedy_hitting, check_valid
cps=[100,200,300,400,500]
w={}
for n in cps:
    if n==500:
        d=json.load(open('/tmp/opencode/796/lb500.json')); w[n]=d['A']
        print('loaded',n,len(w[n]),flush=True); continue
    A,nc,dt=greedy_hitting(n); ok,bad=check_valid(n,A)
    print('cp',n,'size',len(A),'valid',ok,'time',round(dt,2),flush=True)
    w[n]=A
# exact witnesses for baseline/extension from exact_orig.json
ex=json.load(open('/tmp/opencode/796/exact_orig.json'))
exact={}
for k,r in ex.items():
    n=int(k); E=set(r['excluded']); A=[i for i in range(1,n+1) if i not in E]
    exact[n]=A
# build lower bounds n=76..500 from checkpoints >=n and exact sets <=75 not usable for >75; choose best truncated
out={}
for n in range(76,501):
    best=None
    for cp,A in w.items():
        if cp>=n:
            cand=[a for a in A if a<=n]
            if best is None or len(cand)>len(best): best=cand
    ok,bad=check_valid(n,best)
    assert ok,(n,bad)
    out[str(n)]={'n':n,'size':len(best),'lower_bound':len(best),'status':'valid_lower_bound','A':best,
                 'validation':'max product representations <=2'}
json.dump(out,open('/tmp/opencode/796/lower_bounds.json','w'),indent=0)
json.dump({str(k):v for k,v in w.items()},open('/tmp/opencode/796/checkpoints.json','w'))
print('wrote lower_bounds 76..500; sizes sample',[(n,out[str(n)]['size']) for n in [76,100,150,200,300,400,500]])
