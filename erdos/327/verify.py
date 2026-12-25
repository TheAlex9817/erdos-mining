#!/usr/bin/env python3
"""Independent verification for the A398582 extension n=1201..1225.

This script is self-contained (stdlib only) and does not import code/.
It verifies:
  1. Graph edges for n<=1225 are built by direct pair divisibility checks
     ((x+y) | 2xy), independent of the generation formula.
  2. Every stored witness has the claimed size and contains no forbidden pair.
  3. Monotonicity deltas satisfy delta in {0,1}.
  4. For every plateau term (delta=0), and also for the baseline n=1200,
     it reruns the exact PACE-2019 branch-and-reduce solver on a reduced
     instance built from the independently generated graph and checks the
     claimed value.  Increment terms are certified by witness + monotonicity
     a(n) <= a(n-1)+1.
"""
import json, os, subprocess, sys, tempfile, time
from collections import deque

ROOT = os.path.dirname(os.path.abspath(__file__))
SOLVER = os.path.join(ROOT, 'code', 'bin', 'bnr')
BFILE = os.path.join(ROOT, 'results', 'A398582_b-file_1200.txt')
TSV = os.path.join(ROOT, 'results', 'A398582_extended_1201_1225.tsv')
WIT = os.path.join(ROOT, 'results', 'witnesses_A398582_1201_1225.json')
NMAX = 1225

def direct_edges_up_to(nmax):
    E=[]
    for x in range(1,nmax+1):
        for y in range(x+1,nmax+1):
            if (2*x*y) % (x+y) == 0:
                E.append((x,y))
    return E

def edges_for(n, allE):
    return [(u,v) for u,v in allE if v<=n]

def reduce_alpha_upper(n, edges):
    # Independent exact reductions; returns forced + optimum of reduced graph via solver.
    adj=[set() for _ in range(n+1)]
    for u,v in edges:
        adj[u].add(v); adj[v].add(u)
    alive=set(range(1,n+1)); nxt=n+1; log=0
    while True:
        changed=False
        while True:
            f=None
            for v in list(alive):
                if v < len(adj) and len(adj[v]) <= 2:
                    f=v; break
            if f is None: break
            v=f; d=len(adj[v])
            if d==0:
                log+=1; alive.remove(v); changed=True; continue
            if d==1:
                u=next(iter(adj[v])); log+=1
                alive.discard(v); alive.discard(u)
                for z in list(adj[u]):
                    if z!=v: adj[z].discard(u)
                adj[v].clear(); adj[u].clear(); changed=True; continue
            u,w=tuple(adj[v])
            if w in adj[u]:
                log+=1
                for z in (v,u,w):
                    if z in alive:
                        for a in list(adj[z]): adj[a].discard(z)
                        adj[z].clear(); alive.discard(z)
                changed=True; continue
            newnb=(adj[u]|adj[w])-{v,u,w}
            for z in (v,u,w):
                if z in alive:
                    for a in list(adj[z]): adj[a].discard(z)
                    adj[z].clear(); alive.discard(z)
            nid=nxt; nxt+=1
            while len(adj)<=nid: adj.append(set())
            adj[nid]=set(); alive.add(nid)
            for z in newnb:
                adj[nid].add(z); adj[z].add(nid)
            log+=1; changed=True
        if not changed: break
    verts=sorted(alive); idx={u:i+1 for i,u in enumerate(verts)}
    red=[]
    for u in verts:
        for w in adj[u]:
            if w in alive and w>u: red.append((idx[u],idx[w]))
    fd,path=tempfile.mkstemp(prefix='verify_red_',suffix='.edges',dir='/tmp/opencode/327')
    with os.fdopen(fd,'w') as f:
        f.write(f'{len(verts)} {len(red)}\n')
        for u,v in red: f.write(f'{u} {v}\n')
    try:
        cp=subprocess.run(['nice','-n','10',SOLVER,path,'120'],capture_output=True,text=True,timeout=180)
        assert cp.returncode==0, cp.stderr[-500:]
        line=cp.stdout.splitlines()[0]
        assert not line.startswith('TIMEOUT'), 'solver timeout'
        opt=int(line.split()[1])
    finally:
        try: os.remove(path)
        except OSError: pass
    return log+opt, len(verts), len(red)

def main():
    t0=time.time()
    allE=direct_edges_up_to(NMAX)
    print(f'direct graph n<={NMAX}: {len(allE)} forbidden edges')
    # b-file sanity
    vals={}
    for line in open(BFILE):
        if line.strip():
            n,v=map(int,line.split()); vals[n]=v
    assert vals[1200]==829 and len(vals)==1200
    tsv=[]
    for line in open(TSV).read().splitlines()[1:]:
        parts=line.split('\t'); tsv.append({'n':int(parts[0]),'value':int(parts[1]),'delta':int(parts[2]),'isolated':parts[3]=='yes'})
    wits=json.load(open(WIT))
    assert [r['n'] for r in tsv]==list(range(1201,1226))
    prev=829; prev_known=True
    for r in tsv:
        n=r['n']; v=r['value']
        E=edges_for(n,allE)
        adj=[set() for _ in range(n+1)]
        for u,w in E: adj[u].add(w); adj[w].add(u)
        assert r['delta']==v-prev and r['delta'] in (0,1), (n,r['delta'],v,prev)
        iso=(len(adj[n])==0)
        assert iso==r['isolated'], (n,iso,r['isolated'])
        S=wits[str(n)]
        assert len(S)==v and len(set(S))==v and min(S)>=1 and max(S)<=n
        Sset=set(S)
        for x in S:
            for y in adj[x]:
                if y in Sset:
                    raise AssertionError(f'witness pair in graph at n={n}: {(x,y)}')
        # direct divisibility check on every pair as an extra independent test (O(v^2))
        # use adjacency built from direct pair checks already; additionally spot all witness vertices via direct condition:
        L=sorted(S)
        for i in range(len(L)):
            x=L[i]
            for j in range(i+1,len(L)):
                y=L[j]
                if (2*x*y)%(x+y)==0:
                    raise AssertionError(f'direct divisibility in witness n={n}: {(x,y)}')
        # Certification logic:
        if r['delta']==1:
            # a(n) >= v from witness; a(n) <= a(n-1)+1 = prev+1 = v from known prev exact
            assert v==prev+1
            print(f'n={n}: value={v} increment certified by witness (size {v}) and monotonicity')
        else:
            assert v==prev
            up,rv,re=reduce_alpha_upper(n,E)
            assert up==v, f'UPPER BOUND FAIL n={n}: solver says {up}, claimed {v}'
            print(f'n={n}: value={v} plateau certified by exact solver (reduced {rv} vtx/{re} edges, upper={up})')
        prev=v
    # baseline check n=1200 exact
    E1200=edges_for(1200,allE)
    up,rv,re=reduce_alpha_upper(1200,E1200)
    assert up==829, (up,829)
    print(f'n=1200: value=829 baseline rechecked by exact solver (reduced {rv} vtx/{re} edges)')
    print(f'PASS: all 25 new terms verified; elapsed {time.time()-t0:.2f}s')

if __name__=='__main__':
    main()
