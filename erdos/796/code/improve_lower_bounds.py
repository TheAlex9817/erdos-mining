import json,time
from greedy_lb import greedy_hitting, check_valid
lb=json.load(open('/tmp/opencode/796/lower_bounds.json'))
cps=json.load(open('/tmp/opencode/796/checkpoints.json'))
# direct greedy for 76..160
t0=time.time()
for n in range(76,161):
    A,nc,dt=greedy_hitting(n)
    # merge with truncations from checkpoints
    best=A
    for cp,Acp in cps.items():
        if int(cp)>=n:
            cand=[a for a in Acp if a<=n]
            if len(cand)>len(best): best=cand
    ok,bad=check_valid(n,best); assert ok,(n,bad)
    lb[str(n)]={'n':n,'size':len(best),'lower_bound':len(best),'status':'valid_lower_bound','A':best,'validation':'max product representations <=2'}
print('direct greedy 76..160 done in',round(time.time()-t0,2))
json.dump(lb,open('/tmp/opencode/796/lower_bounds.json','w'),indent=0)
print([(n,lb[str(n)]['size']) for n in [76,80,90,100,120,150,160,200,500]])
