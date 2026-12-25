#!/usr/bin/env python3
import subprocess, sys, itertools, time
sys.path.insert(0,'.')
from sat_encode import gen
import os
CAD=os.environ.get('CADICAL','/home/alexis/Documentos/git/General/erdos/tools/bin/cadical')
def check_witness(n, idx):
    if len(set(idx))!=len(idx) or any(not(1<=i<=n) for i in idx): return False
    seen=set()
    for a,b in itertools.combinations_with_replacement(idx,2):
        s=a*a+b*b
        if s in seen: return False
        seen.add(s)
    return True
def solve(n,k,tl=30,extra=None):
    cnf=f'/tmp/opencode/773/sat2_{n}_{k}.cnf'
    meta=gen(n,k,cnf)
    t0=time.time()
    cmd=['timeout',str(tl),'nice','-n','10',CAD,cnf]
    if extra: cmd=['timeout',str(tl),'nice','-n','10',CAD]+extra+[cnf]
    try:
        p=subprocess.run(cmd,capture_output=True,text=True)
    except Exception:
        return ('ERR',None,time.time()-t0,meta)
    dt=time.time()-t0; out=p.stdout
    if 's SATISFIABLE' in out:
        toks=[]
        for line in out.splitlines():
            if line.startswith('v '):
                toks.extend(int(t) for t in line.split()[1:] if t!='0')
        sel=sorted(v for v in toks if 1<=v<=n)
        ok=check_witness(n,sel)
        return ('SAT' if ok else 'BADSAT',sel,dt,meta)
    if 's UNSATISFIABLE' in out: return ('UNSAT',None,dt,meta)
    return ('UNKNOWN',None,dt,meta)
if __name__=='__main__':
    for arg in sys.argv[1:]:
        parts=arg.split(','); n,k,tl=map(int,parts[:3])
        st,sel,dt,meta=solve(n,k,tl)
        print(f'n={n} k={k} status={st} time={dt:.3f} meta={meta} size={None if sel is None else len(sel)}')
        if sel: print('WITNESS',' '.join(map(str,sel)))
