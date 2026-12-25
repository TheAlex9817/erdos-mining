import math, json, time
from pathlib import Path
from array import array

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / 'results'
RESULTS.mkdir(parents=True, exist_ok=True)
NMAX = 10000000
LIMIT = 2 * NMAX

# sieve omega
omega = array('b', [0]) * (LIMIT + 1)
spf = array('i', [0]) * (LIMIT + 1)
primes = []
for i in range(2, LIMIT + 1):
    if spf[i] == 0:
        spf[i] = i; primes.append(i); omega[i] = 1
    for p in primes:
        if p > spf[i] or i * p > LIMIT:
            break
        spf[i * p] = p
        omega[i * p] = omega[i] if p == spf[i] else omega[i] + 1

good = bytearray(LIMIT + 1)
for k in range(2, LIMIT + 1):
    good[k] = 1 if omega[k] > math.log(math.log(k)) else 0

def thr(k): return math.log(math.log(k))

# For each n in new range, find first maximal witness run (start,end) for its a(n).
# We'll compute a(n) on the fly with run scanning per n? Instead compute runs globally and reuse heap logic is overkill.
# Simpler: for record n candidates, scan [n,2n].
import csv
# find n with max a in new range (23) and a few samples
candidates = []
# read csv
maxa = 0
maxns = []
with open(RESULTS / 'a_values_5000001_10000000.csv') as f:
    r = csv.reader(f)
    next(r)
    for row in r:
        n = int(row[0]); a = int(row[1])
        if a > maxa:
            maxa = a; maxns = [n]
        elif a == maxa:
            maxns.append(n)
print('new max', maxa, 'count', len(maxns), 'first', maxns[:5], 'last', maxns[-5])

# Build witness for first max n and last max n and middle
sample_ns = [maxns[0], maxns[len(maxns)//2], maxns[-1], 5000001, 10000000]
# also include 680 (global max) and 1332
sample_ns += [680, 1332]
witnesses = []
for n in sample_ns:
    best = 0; cur = 0; start = None; best_start = None
    for k in range(n, 2 * n + 1):
        if good[k]:
            if cur == 0:
                start = k
            cur += 1
            if cur > best:
                best = cur; best_start = start
        else:
            cur = 0; start = None
    witnesses.append({'n': n, 'a': best, 'witness_start': best_start,
                     'witness_end': best_start + best - 1 if best_start else None})
with open(RESULTS / 'witnesses_sample.json', 'w') as f:
    json.dump(witnesses, f, indent=2)
print(json.dumps(witnesses, indent=2))
# save new max indices (compressed ranges)
ranges = []
if maxns:
    s = p = maxns[0]
    for x in maxns[1:]:
        if x == p + 1:
            p = x
        else:
            ranges.append([s, p]); s = p = x
    ranges.append([s, p])
with open(RESULTS / 'new_max_indices.json', 'w') as f:
    json.dump({'value': maxa, 'count': len(maxns), 'first': maxns[0], 'last': maxns[-1],
               'ranges': ranges}, f)
print('done')
