#!/usr/bin/env python3
"""Build results tables from logs/census_1e9.log."""
import re, sys
from pathlib import Path
root = Path(__file__).resolve().parent.parent
text = (root/'logs/census_1e9.log').read_text()
checks = []
for line in text.splitlines():
    if line.startswith('CHECK '):
        a = line.split(); checks.append([int(x) for x in a[1:]])
counts = first_wit = first_ng = None
for line in text.splitlines():
    if line.startswith('counts:'):
        counts = {int(k):int(v) for k,v in re.findall(r'E(\d+)=(\d+)', line)}
    if line.startswith('first_wit:'):
        first_wit = {int(k):int(v) for k,v in re.findall(r'a(\d+)=(\d+)', line)}
    if line.startswith('first_nongov:'):
        first_ng = {int(k):int(v) for k,v in re.findall(r'ng(\d+)=(\d+)', line)}
K = 8
with open(root/'results/prefix_counts.tsv','w') as f:
    f.write('N\t' + '\t'.join(f'E{k}' for k in range(K+1)) + '\n')
    for row in checks:
        f.write(str(row[0]) + '\t' + '\t'.join(str(x) for x in row[1:]) + '\n')
with open(root/'results/counts_1e9.tsv','w') as f:
    f.write('k\tE_k(10^9)\tdensity_at_10^9\n')
    N = 10**9
    for k in range(K+1):
        f.write(f'{k}\t{counts[k]}\t{counts[k]/N:.9f}\n')
with open(root/'results/records_1e9.tsv','w') as f:
    f.write('k\tfirst_witness_a(k)\tfirst_non_governor_witness_ng(k)\n')
    for k in range(K+1):
        f.write(f'{k}\t{first_wit[k]}\t' + ('none' if first_ng[k]==0 else str(first_ng[k])) + '\n')
print('wrote results/prefix_counts.tsv, counts_1e9.tsv, records_1e9.tsv')
