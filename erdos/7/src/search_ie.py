#!/usr/bin/env python3
"""Batch inclusion-exclusion (z3) search over critical odd modulus sets.

Shardable: --shard i --shards n processes critical sets with index % n == i.
Rows are written incrementally to --out (jsonl), so partial results survive.
"""
import json
import sys
import time
sys.path.insert(0, 'src')
from oddcover import enumerate_critical_sets
from z3_cover import solve_ie


def main(argv):
    args = {}
    rest = argv[1:]
    for i in range(0, len(rest) - 1, 2):
        args[rest[i].lstrip('-')] = rest[i + 1]
    M = int(args.get('M', 21))
    K = int(args.get('K', 10**9))
    Lmax = int(args['Lmax']) if 'Lmax' in args else None
    timeout_ms = int(args.get('timeout_ms', 5000))
    shard = int(args.get('shard', 0))
    shards = int(args.get('shards', 1))
    out = args.get('out')

    t0 = time.time()
    crit = enumerate_critical_sets(M, K, Lmax)
    if int(args.get('min_k', 0)):
        crit = [t for t in crit if len(t[0]) >= int(args['min_k'])]
    if int(args.get('sort_sum', 0)):
        crit.sort(key=lambda t: t[1])
    if 'limit' in args:
        crit = crit[:int(args['limit'])]
    t_enum = time.time() - t0
    counts = {}
    max_lcm = 0
    witness = None
    rows = 0
    f = open(out, 'w') if out else None
    for idx, (S, s, L) in enumerate(crit):
        if idx % shards != shard:
            continue
        max_lcm = max(max_lcm, L)
        r = solve_ie(S, timeout_ms)
        counts[r['result']] = counts.get(r['result'], 0) + 1
        row = {'moduli': list(S), 'sum': str(s), 'lcm': L,
               'result': r['result'], 'seconds': r['seconds']}
        if r['result'] == 'sat':
            row['witness'] = r.get('witness')
            witness = row
        if f:
            f.write(json.dumps(row) + '\n')
            f.flush()
        rows += 1
        if witness:
            break
    if f:
        f.close()
    summary = {
        'M': M, 'K': K, 'Lmax': Lmax, 'timeout_ms': timeout_ms,
        'shard': shard, 'shards': shards,
        'critical_sets': len(crit), 'checked': rows,
        'counts': counts, 'max_lcm_checked': max_lcm,
        'enum_seconds': round(t_enum, 2),
        'total_seconds': round(time.time() - t0, 2),
        'witness': witness,
    }
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
