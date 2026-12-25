#!/usr/bin/env python3
import argparse, json, math, time, os

def ordered_bell(n):
    # Fubini numbers
    a=[0]*(n+1)
    a[0]=1
    for i in range(1,n+1):
        s=0
        for k in range(1,i+1):
            s += math.comb(i,k)*a[i-k]
        a[i]=s
    return a

def strict_pattern(vals):
    uniq=sorted(set(vals))
    if len(uniq)!=len(vals):
        return None
    rank={v:i for i,v in enumerate(uniq)}
    return tuple(rank[v] for v in vals)

def weak_pattern(vals):
    uniq=sorted(set(vals))
    rank={v:i for i,v in enumerate(uniq)}
    return tuple(rank[v] for v in vals)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--N', type=int, required=True)
    ap.add_argument('--Kmax', type=int, default=7)
    ap.add_argument('--outdir', required=True)
    ap.add_argument('--checkpoint', type=int, default=100000)
    args=ap.parse_args()
    N=args.N; Kmax=args.Kmax
    t0=time.time()
    # phi sieve
    phi=list(range(N+1))
    for i in range(2,N+1):
        if phi[i]==i:  # prime
            for j in range(i,N+1,i):
                phi[j]-=phi[j]//i
    t1=time.time()
    totals_strict={k:math.factorial(k) for k in range(1,Kmax+1)}
    totals_weak={k:ordered_bell(Kmax)[k] for k in range(1,Kmax+1)}
    seen_strict={k:set() for k in range(1,Kmax+1)}
    seen_weak={k:set() for k in range(1,Kmax+1)}
    first_strict={k:{} for k in range(1,Kmax+1)}
    first_weak={k:{} for k in range(1,Kmax+1)}
    first_reach_strict={k:None for k in range(1,Kmax+1)}
    first_reach_weak={k:None for k in range(1,Kmax+1)}
    F_changes_strict=[]
    F_changes_weak=[]
    F_cur_strict=1
    F_cur_weak=1
    last_report=0
    for i in range(2,N+1):
        for k in range(1,Kmax+1):
            start=i-k+1
            if start<2:
                continue
            vals=phi[start:i+1]
            ps=strict_pattern(vals)
            if ps is not None:
                if ps not in first_strict[k]:
                    first_strict[k][ps]=i
                seen_strict[k].add(ps)
            pw=weak_pattern(vals)
            if pw not in first_weak[k]:
                first_weak[k][pw]=i
            seen_weak[k].add(pw)
        # update first reach
        for k in range(1,Kmax+1):
            if first_reach_strict[k] is None and len(seen_strict[k])==totals_strict[k]:
                first_reach_strict[k]=i
            if first_reach_weak[k] is None and len(seen_weak[k])==totals_weak[k]:
                first_reach_weak[k]=i
        # F(n)
        f_s=1
        for k in range(Kmax,0,-1):
            if len(seen_strict[k])==totals_strict[k]:
                f_s=k; break
        f_w=1
        for k in range(Kmax,0,-1):
            if len(seen_weak[k])==totals_weak[k]:
                f_w=k; break
        if f_s!=F_cur_strict:
            F_changes_strict.append({'n':i,'F':f_s})
            F_cur_strict=f_s
        if f_w!=F_cur_weak:
            F_changes_weak.append({'n':i,'F':f_w})
            F_cur_weak=f_w
        if i-last_report>=args.checkpoint:
            last_report=i
            print(f"i={i} F_strict={F_cur_strict} F_weak={F_cur_weak} seen_strict={[len(seen_strict[k]) for k in range(1,Kmax+1)]} seen_weak={[len(seen_weak[k]) for k in range(1,Kmax+1)]} t={time.time()-t0:.1f}", flush=True)
    t2=time.time()
    # missing patterns for first uncovered k
    def missing_for(conv_seen, totals, Kmax):
        out={}
        for k in range(1,Kmax+1):
            if len(conv_seen[k])<totals[k]:
                # generate all patterns? For strict use permutations; weak use all sequences with all ranks present.
                pass
        return out
    # strict decreasing first occurrences
    dec_first={}
    for k in range(1,Kmax+1):
        pat=tuple(range(k-1,-1,-1))
        dec_first[k]=first_strict[k].get(pat)
    # last appearing pattern per k (max first occurrence)
    last_strict={}
    last_weak={}
    for k in range(1,Kmax+1):
        if first_strict[k]:
            p=max(first_strict[k].items(), key=lambda x:x[1])
            last_strict[k]={'pattern':list(p[0]),'n':p[1]}
        if first_weak[k]:
            p=max(first_weak[k].items(), key=lambda x:x[1])
            last_weak[k]={'pattern':list(p[0]),'n':p[1]}
    result={
        'N':N,
        'Kmax':Kmax,
        'time_sieve_sec':t1-t0,
        'time_total_sec':t2-t0,
        'totals_strict':{str(k):totals_strict[k] for k in range(1,Kmax+1)},
        'totals_weak':{str(k):totals_weak[k] for k in range(1,Kmax+1)},
        'final_seen_strict':{str(k):len(seen_strict[k]) for k in range(1,Kmax+1)},
        'final_seen_weak':{str(k):len(seen_weak[k]) for k in range(1,Kmax+1)},
        'F_strict_final':F_cur_strict,
        'F_weak_final':F_cur_weak,
        'first_reach_strict':{str(k):first_reach_strict[k] for k in range(1,Kmax+1)},
        'first_reach_weak':{str(k):first_reach_weak[k] for k in range(1,Kmax+1)},
        'F_changes_strict':F_changes_strict,
        'F_changes_weak':F_changes_weak,
        'strict_decreasing_first_occurrence':{str(k):dec_first[k] for k in range(1,Kmax+1)},
        'last_appearing_strict':last_strict,
        'last_appearing_weak':last_weak,
    }
    os.makedirs(args.outdir, exist_ok=True)
    outpath=os.path.join(args.outdir, f'compute_N{N}.json')
    with open(outpath,'w') as f:
        json.dump(result,f,indent=2)
    # save first occurrence maps for k up to final+1 maybe
    maps={'strict':{},'weak':{}}
    for k in range(1,Kmax+1):
        maps['strict'][str(k)]={','.join(map(str,p)):n for p,n in first_strict[k].items()}
        maps['weak'][str(k)]={','.join(map(str,p)):n for p,n in first_weak[k].items()}
    with open(os.path.join(args.outdir, f'firstocc_N{N}.json'),'w') as f:
        json.dump(maps,f)
    print('WROTE',outpath)
    print(json.dumps(result,indent=2))

if __name__=='__main__':
    main()
