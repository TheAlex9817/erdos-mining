#!/usr/bin/env python3
"""Encode existence of a k-element additive 2-basis A subset [0,L] covering [0,L].

Outputs DIMACS CNF to stdout or solves via cadical.
Usage: sat_basis.py L k [--cnf FILE] [--solve] [--timeout SEC]
"""
import sys, subprocess, argparse, tempfile, os, time

def build_cnf(L, k):
    # variable ids start at 1
    nxt = 1
    def newvar():
        nonlocal nxt
        v = nxt; nxt += 1; return v
    x = [newvar() for _ in range(L+1)]
    clauses = []
    # fix x_0 and x_1 true (for L>=1)
    clauses.append([x[0]])
    if L >= 1:
        clauses.append([x[1]])
    # pair vars y[a,b] for a<b, a+b<=L
    # coverage clause for each s in [0,L]
    pair_vars_by_sum = [[] for _ in range(L+1)]
    for s in range(L+1):
        for a in range(0, s//2 + 1):
            b = s - a
            if a > L or b > L:
                continue
            if a == b:
                pair_vars_by_sum[s].append(('lit', x[a]))
            else:
                y = newvar()
                # y <-> x[a] & x[b]
                clauses.append([-y, x[a]])
                clauses.append([-y, x[b]])
                clauses.append([-x[a], -x[b], y])
                pair_vars_by_sum[s].append(('var', y))
    # coverage clauses
    for s in range(L+1):
        cl = []
        for typ, v in pair_vars_by_sum[s]:
            cl.append(v)
        clauses.append(cl)
    # sequential counter for at most k true among x[0..L]
    # Variables s[i][j], i=0..L, j=1..k
    # Use standard Sinz encoding
    if k >= L+1:
        pass
    else:
        s_var = [[None]*(k+1) for _ in range(L+1)]
        for i in range(L+1):
            for j in range(1, k+1):
                s_var[i][j] = newvar()
        # clauses
        # i=0
        clauses.append([-x[0], s_var[0][1]])
        for j in range(2, k+1):
            clauses.append([-s_var[0][j]])
        for i in range(1, L+1):
            clauses.append([-x[i], s_var[i][1]])
            clauses.append([-s_var[i-1][1], s_var[i][1]])
            for j in range(2, k+1):
                clauses.append([-x[i], -s_var[i-1][j-1], s_var[i][j]])
                clauses.append([-s_var[i-1][j], s_var[i][j]])
            # forbid k+1
            clauses.append([-x[i], -s_var[i-1][k]])
    return x, pair_vars_by_sum, nxt-1, clauses

def write_cnf(path, nvars, clauses):
    with open(path, 'w') as f:
        f.write(f"p cnf {nvars} {len(clauses)}\n")
        for cl in clauses:
            f.write(' '.join(map(str, cl)) + ' 0\n')

def parse_solution(path, x):
    if not os.path.exists(path):
        return None
    vals = {}
    for line in open(path):
        if line.startswith('v '):
            for tok in line.split()[1:]:
                t = int(tok)
                if t == 0: continue
                vals[abs(t)] = (t > 0)
    return [i for i, v in enumerate(x) if vals.get(v, False)]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('L', type=int)
    ap.add_argument('k', type=int)
    ap.add_argument('--cnf')
    ap.add_argument('--solve', action='store_true')
    ap.add_argument('--timeout', type=int, default=300)
    ap.add_argument('--solver', default='/home/alexis/Documentos/git/General/erdos/tools/bin/cadical')
    args = ap.parse_args()
    x, pairs, nvars, clauses = build_cnf(args.L, args.k)
    if args.cnf:
        write_cnf(args.cnf, nvars, clauses)
        print(f"wrote {args.cnf}: vars={nvars} clauses={len(clauses)}")
    if args.solve:
        with tempfile.TemporaryDirectory(dir='/tmp/opencode/791') as td:
            cnfp = os.path.join(td, 'f.cnf')
            write_cnf(cnfp, nvars, clauses)
            solp = os.path.join(td, 'sol.txt')
            logp = os.path.join(td, 'log.txt')
            t0 = time.time()
            try:
                p = subprocess.run([args.solver, '-q', '-w', solp, cnfp], capture_output=True,
                                   text=True, timeout=args.timeout)
                rc = p.returncode
                out = p.stdout + p.stderr
            except subprocess.TimeoutExpired as e:
                rc = 124
                out = (e.stdout or '') + (e.stderr or '')
                if isinstance(out, bytes): out = out.decode()
            dt = time.time()-t0
            status = {10:'SAT',20:'UNSAT',0:'UNKNOWN',124:'TIMEOUT'}.get(rc, f'RC{rc}')
            print(f"L={args.L} k={args.k} status={status} time={dt:.2f}s")
            if rc == 10:
                A = parse_solution(solp, x)
                print(f"size={len(A)} A={A}")
                # verify
                S=set()
                for i,a in enumerate(A):
                    for b in A[i:]: S.add(a+b)
                pref=0
                while pref in S: pref+=1
                print(f"verified_prefix={pref-1}")

if __name__ == '__main__':
    main()
