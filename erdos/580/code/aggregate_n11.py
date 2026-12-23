#!/usr/bin/env python3
"""Aggregate the 16 sharded n=11 summaries and cross-check the graph count."""
import glob
import re
import os

A000088_11 = 1018997864

base = os.path.join(os.path.dirname(__file__), '..', 'logs', 'n11')
tot = dict(total=0, sat580=0, miss580=0, satKS=0, missKS=0, ks_exact_mismatch=0)
k0 = {}
trees = ''
files = sorted(glob.glob(os.path.join(base, 's*.out')))
assert len(files) == 16, files
for f in files:
    for line in open(f):
        if line.startswith('total='):
            for k, v in re.findall(r'(\w+)=(\d+)', line):
                tot[k] += int(v)
        elif line.startswith('k0hist:'):
            for k, v in re.findall(r'(\d+):(\d+)', line):
                k0[int(k)] = k0.get(int(k), 0) + int(v)
        elif line.startswith('trees:'):
            trees = line.strip()
out = []
out.append('n=11 sharded run: 16 shards (geng -q 11 r/16 | check580 --n 11 --mode both)')
out.append('total=%d (A000088(11)=%d, %s)' % (tot['total'], A000088_11,
           'MATCH' if tot['total'] == A000088_11 else 'MISMATCH'))
for k in ('sat580', 'miss580', 'satKS', 'missKS', 'ks_exact_mismatch'):
    out.append('%s=%d' % (k, tot[k]))
out.append('k0hist: ' + ' '.join('%d:%d' % (k, k0[k]) for k in sorted(k0)))
out.append(trees)
text = '\n'.join(out) + '\n'
print(text, end='')
open(os.path.join(base, 'aggregate.txt'), 'w').write(text)
assert tot['total'] == A000088_11
assert tot['miss580'] == 0 and tot['missKS'] == 0
