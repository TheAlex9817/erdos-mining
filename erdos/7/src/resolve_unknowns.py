#!/usr/bin/env python3
"""Re-run only the 'unknown' rows of a sweep with a longer z3 timeout.

Usage: resolve_unknowns.py --in 'out/ie_M33_s*.jsonl' --timeout_ms 120000 \
                           --out out/ie_M33_deep.jsonl [--shard i --shards n]
"""
import glob
import json
import sys
import time
sys.path.insert(0, 'src')
from z3_cover import solve_ie


def main(argv):
    args = {}
    rest = argv[1:]
    for i in range(0, len(rest) - 1, 2):
        args[rest[i].lstrip('-')] = rest[i + 1]
    pattern = args['in']
    timeout_ms = int(args.get('timeout_ms', 120000))
    shard = int(args.get('shard', 0))
    shards = int(args.get('shards', 1))
    out = args.get('out')
    min_lcm = int(args.get('min_lcm', 0))

    rows, seen = [], set()
    for path in sorted(glob.glob(pattern)):
        with open(path) as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                r = json.loads(line)
                t = tuple(r['moduli'])
                if r['result'] == 'unknown' and t not in seen and r['lcm'] >= min_lcm:
                    seen.add(t)
                    rows.append(r)

    counts = {}
    f = open(out, 'w') if out else None
    t0 = time.time()
    done = 0
    for idx, r in enumerate(rows):
        if idx % shards != shard:
            continue
        res = solve_ie(r['moduli'], timeout_ms)
        counts[res['result']] = counts.get(res['result'], 0) + 1
        row = {'moduli': r['moduli'], 'sum': r['sum'], 'lcm': r['lcm'],
               'result': res['result'], 'seconds': res['seconds']}
        if res['result'] == 'sat':
            row['witness'] = res.get('witness')
        if f:
            f.write(json.dumps(row) + '\n')
            f.flush()
        done += 1
    if f:
        f.close()
    print(json.dumps({'unknown_input': len(rows), 'rerun': done,
                      'counts': counts, 'timeout_ms': timeout_ms,
                      'seconds': round(time.time() - t0, 2)}, indent=2))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
