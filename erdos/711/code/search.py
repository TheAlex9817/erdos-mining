import sys, time
from pysat.solvers import Cadical195
from pysat.card import CardEnc, EncType
n=int(sys.argv[1]); t=int(sys.argv[2])
# prime powers q=p^e<=n maximal per prime
def primes_upto(n):
    return [p for p in range(2,n+1) if all(p%d for d in range(2,int(p**.5)+1))]
pp=[]; Qof={}
for p in primes_upto(n):
    q=p
    while q*p<=n: q*=p
    pp.append(q); Qof[p]=q
# var ids: s_k for k=2..n ; h_j ; a_q_c one-hot a mod q
sid={k:i+1 for i,k in enumerate(range(2,n+1))}
hid={j:(n-1)+1+j for j in range(t)}
nxt=(n-1)+t+1; aid={}
for q in pp:
    for c in range(q): aid[q,c]=nxt; nxt+=1
clauses=[]
for q in pp:
    cs=[aid[q,c] for c in range(q)]
    clauses.append(cs)
    for i in range(q):
        for j in range(i+1,q): clauses.append([-cs[i],-cs[j]])
def prime_power_factors(k):
    out=[]; d=2
    while d*d<=k:
        if k%d==0:
            q=1
            while k%d==0: k//=d; q*=d
            out.append(q)
        d+=1 if d==2 else 2
    if k>1: out.append(k)
    return out
for k in range(2,n+1):
    facs=prime_power_factors(k)
    for j in range(t):
        # if s_k and a = -j mod q for all q|k (q prime power factor) then h_j
        clause=[-sid[k]]
        for q in facs:
            # prime of q
            p=q
            for pp_ in primes_upto(q):
                if q%pp_==0: p=pp_; break
            Q=Qof[p]
            clause+=[aid[Q,c] for c in range(Q) if c%q!=(-j)%q]
        clause.append(hid[j])
        clauses.append(clause)
lits=[hid[j] for j in range(t)]+[-sid[k] for k in range(2,n+1)]
enc=CardEnc.atmost(lits=lits,bound=(n-1)-1,top_id=nxt-1,encoding=EncType.totalizer)
clauses+=enc.clauses; nxt=enc.nv+1
enc2=CardEnc.atleast(lits=[sid[k] for k in range(2,n+1)],bound=2,top_id=nxt-1,encoding=EncType.totalizer)
clauses+=enc2.clauses
print('n',n,'t',t,'prime powers',pp,'vars',enc2.nv,'clauses',len(clauses),flush=True)
t0=time.time()
with Cadical195(bootstrap_with=clauses) as solver:
    phases=[sid[k] if k>2*n//3 else -sid[k] for k in range(2,n+1)]+[-hid[j] for j in range(t)]
    solver.set_phases(phases)
    sat=solver.solve()
    print('SAT' if sat else 'UNSAT','time',round(time.time()-t0,2),flush=True)
    if sat:
        model=set(solver.get_model())
        print('S',[k for k in range(2,n+1) if sid[k] in model])
        print('H',[j for j in range(t) if hid[j] in model])
        print('a mod q',{q:[c for c in range(q) if aid[q,c] in model] for q in pp})
