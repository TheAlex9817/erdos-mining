import sys, json, time
from collections import defaultdict
from itertools import combinations
from pysat.formula import WCNF
from pysat.examples.rc2 import RC2
n=int(sys.argv[1])
t0=time.time()
pairs=defaultdict(list)
for a in range(1,n+1):
    for b in range(a+1,n+1):
        pairs[a*b].append((a,b))
clauses=set()
for m,ps in pairs.items():
    if len(ps)>=3:
        for tri in combinations(ps,3):
            clauses.add(tuple(sorted(v for p in tri for v in p)))
clauses=sorted(clauses)
wcnf=WCNF()
for cl in clauses: wcnf.append(list(cl))
for i in range(1,n+1): wcnf.append([-i], weight=1)
rc2=RC2(wcnf, solver='cadical195', verbose=0)
model=rc2.compute()
E=sorted(v for v in model if v>0)
res={'n':n,'a':n-len(E),'excluded':E,'cost':len(E),'residual_vars':n,'residual_clauses':len(clauses),
     'status':'optimal_solver_trusted','solver':'pysat.RC2 1.9.dev27 + cadical195','time':round(time.time()-t0,4)}
print(json.dumps(res))
