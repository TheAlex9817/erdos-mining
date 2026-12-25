import time, math, json, sys, os
from fractions import Fraction
import numpy as np
from scipy.optimize import milp, linprog, LinearConstraint, Bounds
from scipy import sparse

def spf_upto(n):
    spf=list(range(n+1))
    for i in range(2,int(n**.5)+1):
        if spf[i]==i:
            for j in range(i*i,n+1,i):
                if spf[j]==j: spf[j]=i
    return spf

def vp_fact(n,p):
    t=0
    while n: n//=p; t+=n
    return t

def factor(x,spf):
    fac={}
    while x>1:
        p=spf[x]; c=0
        while x%p==0: x//=p; c+=1
        fac[p]=c
    return fac

def build(n,M,spf):
    pr=[p for p in range(2,n+1) if spf[p]==p]
    pidx={p:i for i,p in enumerate(pr)}
    xs=[]; rows=[]; cols=[]; data=[]
    for j in range(n+1,M+1):
        x=j; fac={}
        while x>1:
            p=spf[x]; c=0
            while x%p==0: x//=p; c+=1
            fac[p]=c
        if max(fac)>n: continue
        col=len(xs); xs.append(j)
        for p,c in fac.items():
            rows.append(pidx[p]); cols.append(col); data.append(c)
    rhs=[vp_fact(n,p) for p in pr]
    A=sparse.csr_matrix((data,(rows,cols)),shape=(len(pr),len(xs)))
    return pr,xs,A,np.array(rhs,float),rhs

def lp_feasible(n,M,spf,verbose=False):
    t0=time.time()
    pr,xs,A,rhsf,rhsi=build(n,M,spf)
    res=linprog(np.zeros(len(xs)),A_eq=A,b_eq=rhsf,bounds=(0,1),method='highs')
    if verbose:
        print(f"  LP n={n} M={M} vars={len(xs)} status={res.status} t={time.time()-t0:.2f}",flush=True)
    return res.status==0, res

def milp_feasible(n,M,spf,tlim=300,verbose=False):
    t0=time.time()
    pr,xs,A,rhsf,rhsi=build(n,M,spf)
    r=milp(c=np.zeros(len(xs)),integrality=np.ones(len(xs)),bounds=Bounds(0,1),
           constraints=LinearConstraint(A,rhsf,rhsf),
           options={'time_limit':tlim,'presolve':True,'disp':False})
    if verbose:
        print(f"  MILP n={n} M={M} vars={len(xs)} status={r.status} t={time.time()-t0:.2f}",flush=True)
    return r,xs,time.time()-t0

def find_lp_threshold(n,spf,dguess=None,verbose=True):
    if dguess is None:
        dguess = 0.215*n/math.log(n)
    M0 = int(round(2*n + dguess))
    # bracket around M0
    step=40
    lo=M0-step; hi=M0+step
    ok,_=lp_feasible(n,hi,spf,verbose)
    while not ok:
        hi += step; step*=2
        ok,_=lp_feasible(n,hi,spf,verbose)
    step=40
    ok,res=lp_feasible(n,lo,spf,verbose)
    while ok:
        hi=lo; lo -= step; step*=2
        ok,res=lp_feasible(n,lo,spf,verbose)
    # invariant: lo infeasible, hi feasible
    while hi-lo>1:
        mid=(lo+hi)//2
        ok,_=lp_feasible(n,mid,spf,verbose)
        if ok: hi=mid
        else: lo=mid
    return hi,lo  # M_LP=hi, hi-1=lo proved LP-infeasible

def exact_D(n,f,pr,xs,spf,y):
    pidx={p:i for i,p in enumerate(pr)}
    D=sum(Fraction(vp_fact(n,p))*y[i] for i,p in enumerate(pr))
    for j in xs:
        fac=factor(j,spf)
        if max(fac)>n: continue
        aty=sum(Fraction(c)*y[pidx[p]] for p,c in fac.items())
        excess=aty-(1 if j>=f else 0)
        if excess>0: D-=excess
    return D

def dual_certificate(n,f,spf,verbose=True):
    t0=time.time()
    K=50
    while True:
        pr,xs,A,rhsf,rhsi=build(n,f+K,spf)
        c=np.array([1.0 if j>=f else 0.0 for j in xs])
        res=linprog(c,A_eq=A,b_eq=rhsf,bounds=(0,1),method='highs')
        if res.status==0:
            break
        K*=2
        if K>2000:
            raise RuntimeError(f"LP for dual not feasible at n={n} f={f} status={res.status}")
    yf=res.eqlin.marginals
    D=None
    for den in [10**6, 10**7, 10**8, 10**5, 10**9, 10**4]:
        y=[Fraction(float(v)).limit_denominator(den) for v in yf]
        D=exact_D(n,f,pr,xs,spf,y)
        if D>0:
            if verbose: print(f"  dual n={n} f={f} K={K} LPobj={res.fun:.6f} D={D} ({float(D):.6f}) den={den} t={time.time()-t0:.2f}",flush=True)
            return y,D,pr,res.fun
    raise RuntimeError(f"rational rounding failed D={D} n={n} f={f}")

def solve_one(n,spf,dguess=None,tlim=None,save_dir='.'):
    if tlim is None: tlim=int(os.environ.get('MILP_TLIM','240'))
    tstart=time.time()
    print(f"=== n={n} ===",flush=True)
    M,lo=find_lp_threshold(n,spf,dguess=dguess,verbose=True)
    print(f"  LP threshold M_LP={M} (LP infeasible at {lo}) elapsed={time.time()-tstart:.1f}s",flush=True)
    r,xs,tm=milp_feasible(n,M,spf,tlim=tlim,verbose=True)
    if r.status!=0:
        print(f"  n={n} MILP at M_LP status={r.status} (1=timeout,2=infeasible) -> integrality gap or timeout",flush=True)
        return {'n':n,'M_LP':M,'milp_status':r.status,'time':time.time()-tstart}
    sel=sorted(xs[j] for j in range(len(xs)) if r.x[j]>0.5)
    assert len(sel)==len(set(sel)) and all(n<j<=M for j in sel) and max(sel)==M
    # verify witness exponents
    decomp={p:0 for p in range(2,n+1) if spf[p]==p}
    for j in sel:
        for p,c in factor(j,spf).items():
            assert p<=n
            decomp[p]+=c
    for p in decomp:
        assert decomp[p]==vp_fact(n,p), (n,p)
    print(f"  witness ok size={len(sel)} max={max(sel)} t_milp={tm:.1f}s",flush=True)
    y,D,pr,lpobj=dual_certificate(n,M,spf,verbose=True)
    cert={'n':n,'f':M,'witness':sel,'primes':pr,
          'dual_y':[[y[i].numerator,y[i].denominator] for i in range(len(pr))],
          'D':[D.numerator,D.denominator],'lp_obj_float':float(lpobj),
          'method':'LP threshold infeasible at f-1; MILP witness; exact rational dual D>0'}
    path=os.path.join(save_dir,f'cert390-{n}.json')
    with open(path,'w') as fh: json.dump(cert,fh,separators=(',',':'))
    dt=time.time()-tstart
    print(f"  DONE n={n} f={M} delta={M-2*n} D={D} total={dt:.1f}s saved={path}",flush=True)
    return {'n':n,'f':M,'delta':M-2*n,'D':str(D),'D_float':float(D),'time':dt,'status':'certified'}

if __name__=='__main__':
    ns=[int(x) for x in sys.argv[1:]]
    spf=spf_upto(2*max(ns)+2000)
    outdir=os.environ.get('OUTDIR','.')
    os.makedirs(outdir,exist_ok=True)
    for n in ns:
        try:
            solve_one(n,spf,save_dir=outdir)
        except Exception as e:
            print(f"ERROR n={n}: {e}",flush=True)
