#!/usr/bin/env python3
"""Extend OEIS A398582 (variant 2) beyond the published b-file frontier n=1200.

For every n, isolated-n steps use a(n)=a(n-1)+1 and append n to the previous
witness.  Non-isolated steps call the exact branch-and-reduce solver, verify
the lifted witness directly against (x+y) | 2xy, and record exactness.
"""
import argparse
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from graph import forbidden_edges, adjacency, is_independent
from solve_common import solve_instance


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--start', type=int, default=1201)
    ap.add_argument('--end', type=int, default=1225)
    ap.add_argument('--bfile', default=os.path.join(os.path.dirname(HERE), 'results', 'A398582_b-file_1200.txt'))
    ap.add_argument('--out-results', default=os.path.join(os.path.dirname(HERE), 'results', 'extension_records.json'))
    ap.add_argument('--out-witnesses', default=os.path.join(os.path.dirname(HERE), 'results', 'witnesses_A398582_1201_1225.json'))
    ap.add_argument('--solver', default=os.path.join(HERE, 'bin', 'bnr'))
    ap.add_argument('--timelimit', type=float, default=90.0)
    args = ap.parse_args()

    # Bootstrap from the published frontier: solve n=1200 exactly and check b-file.
    vals = [int(line.split()[1]) for line in open(args.bfile) if line.strip()]
    assert len(vals) >= 1200 and vals[1199] == 829
    if args.start == 1201:
        base = solve_instance(1200, 2, solver=args.solver, timelimit=args.timelimit)
        assert base['value'] == 829
        prev = set(base['witness'])
    else:
        raise SystemExit('This packaged driver starts from the published frontier at n=1200.')

    results = []
    witnesses = {}
    t_all = time.time()
    for n in range(args.start, args.end + 1):
        adj = adjacency(n, 2)
        if len(adj[n]) == 0:
            S = sorted(prev | {n})
            ok, bad = is_independent(S, adj)
            assert ok, bad
            rec = {'n': n, 'value': len(S), 'solver_time_sec': 0.0, 'isolated': True}
        else:
            r = solve_instance(n, 2, solver=args.solver, timelimit=args.timelimit)
            assert r['value'] in (len(prev), len(prev) + 1)
            S = r['witness']
            rec = {
                'n': n, 'value': r['value'], 'solver_time_sec': r['solver_time_sec'],
                'isolated': False, 'forced': r['forced'],
                'reduced_vertices': r['reduced_vertices'],
                'reduced_edges': r['reduced_edges'],
            }
        prev = set(S)
        results.append(rec)
        witnesses[str(n)] = sorted(prev)
        print(json.dumps(rec), flush=True)
        with open(args.out_results, 'w') as f:
            json.dump(results, f, indent=2)
        with open(args.out_witnesses, 'w') as f:
            json.dump(witnesses, f)
    print('total_wall_sec', round(time.time() - t_all, 2))


if __name__ == '__main__':
    main()
