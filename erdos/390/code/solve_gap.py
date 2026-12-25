import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import solve_exact as S
n=int(sys.argv[1]); Mlast=int(sys.argv[2]); outdir=sys.argv[3]
spf=S.spf_upto(Mlast+100)
cur=Mlast+1; t0=time.time(); f=None
while cur<=Mlast+20:
    r,xs,tm=S.milp_feasible(n,cur,spf,tlim=240,verbose=True)
    if r.status==0:
        f=cur; break
    if r.status==2:
        cur+=1; continue
    raise SystemExit(f"status {r.status}")
if f is None: raise SystemExit("no feasible found")
sel=sorted(xs[j] for j in range(len(xs)) if r.x[j]>0.5)
# verify witness exponents
primes=[p for p in range(2,n+1) if spf[p]==p]
tot={p:0 for p in primes}
for j in sel:
    for p,c in S.factor(j,spf).items():
        assert p<=n; tot[p]+=c
for p in primes: assert tot[p]==S.vp_fact(n,p)
# compute LP dual at T=f with J=(n,f+50] (will be D=0 if LP feasible at f-1)
pr,xs2,A,rhsf,rhsi=S.build(n,f+50,spf)
c=[1.0 if j>=f else 0.0 for j in xs2]
res=S.linprog(c,A_eq=A,b_eq=rhsf,bounds=(0,1),method='highs')
print('LP at f status',res.status,'fun',res.fun,flush=True)
yf=res.eqlin.marginals
bestD=None; besty=None; bestden=None
for den in [10**6,10**7,10**5,10**8]:
    y=[S.Fraction(float(v)).limit_denominator(den) for v in yf]
    D=S.exact_D(n,f,pr,xs2,spf,y)
    if bestD is None or D>bestD:
        bestD=D; besty=y; bestden=den
print('exact D',bestD,flush=True)
cert={'n':n,'f':f,'witness':sel,'primes':pr,
      'dual_y':[[besty[i].numerator,besty[i].denominator] for i in range(len(pr))],
      'D':[bestD.numerator,bestD.denominator],
      'lp_obj_float':float(res.fun),
      'lower_bound_method':'solver_trusted: HiGHS MILP proved infeasible at M=f-1; LP relaxation feasible there (D=0)',
      'milp_infeasible_at':f-1}
p=os.path.join(outdir,f'cert390-{n}.json')
json.dump(cert,open(p,'w'),separators=(',',':'))
print(f'DONE n={n} f={f} delta={f-2*n} D={bestD} total={time.time()-t0:.1f}s saved={p}',flush=True)
