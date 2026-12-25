#!/usr/bin/env python3
import csv, math, json, os, sys
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
path = sys.argv[1] if len(sys.argv)>1 else os.path.join(BASE,"results","scan_2000000.csv")
rows=[]
with open(path) as f:
    r=csv.DictReader(f)
    for row in r:
        rows.append(row)
primes=[int(x["p"]) for x in rows]
Ls={int(x["p"]):int(x["L"]) for x in rows}
maxL=max(Ls.values()); maxLp=max(Ls,key=lambda p:Ls[p])
ratios={p:Ls[p]/(p**0.75) for p in Ls}
maxr=max(ratios.values()); maxrp=max(ratios,key=lambda p:ratios[p])
viol=[p for p in Ls if Ls[p] > p**0.75 + 1e-9]
print("num_primes",len(primes))
print("min_p",min(primes),"max_p",max(primes))
print("max_L",maxL,"at",maxLp)
print("max_ratio",repr(maxr),"at",maxrp,"L",Ls[maxrp])
print("violations",len(viol), viol[:10])
# ranges
for bound in [100000,200000,1000000,2000000]:
    sub=[p for p in primes if p<=bound]
    mL=max(Ls[p] for p in sub); mp=max(sub,key=lambda p:Ls[p])
    mr=max(Ls[p]/(p**0.75) for p in sub); mrp=max(sub,key=lambda p:Ls[p]/(p**0.75))
    print(f"<= {bound}: primes={len(sub)} maxL={mL} at {mp} maxratio={mr:.10f} at {mrp}")
# checkpoints
for target in [97,997,9973,99991]:
    # nearest prime <= target
    cand=[p for p in primes if p<=target]
    p=max(cand)
    print("checkpoint",target,"->",p,"L",Ls[p])
# top by L
top=sorted(Ls.items(), key=lambda kv:-kv[1])[:10]
print("top10_L",top)
# save summary json
summary={
 "P":int(max(primes)),
 "num_primes":len(primes),
 "max_L":int(maxL),
 "max_L_prime":int(maxLp),
 "max_ratio_p0.75":float(maxr),
 "max_ratio_prime":int(maxrp),
 "all_ratio_le_1": bool(maxr<=1+1e-12),
 "violations_count":len(viol),
 "ranges":{}
}
for bound in [100000,200000,1000000,2000000]:
    sub=[p for p in primes if p<=bound]
    summary["ranges"][str(bound)]={"primes":len(sub),
        "max_L":int(max(Ls[p] for p in sub)),
        "max_L_prime":int(max(sub,key=lambda p:Ls[p])),
        "max_ratio":float(max(Ls[p]/(p**0.75) for p in sub)),
        "max_ratio_prime":int(max(sub,key=lambda p:Ls[p]/(p**0.75)))}
with open(os.path.join(BASE,"results","summary.json"),"w") as f:
    json.dump(summary,f,indent=2)
print("summary written")
