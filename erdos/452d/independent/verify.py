import math, json, csv, time, gzip
def open_csv(path):
    return gzip.open(path, 'rt') if str(path).endswith('.gz') else open(path)
from pathlib import Path
from array import array

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / 'results'
NMAX = 10000000
LIMIT = 2 * NMAX

t0 = time.time()

# Independent omega: sieve all primes, then increment omega for multiples
is_p = bytearray([1]) * (LIMIT + 1)
is_p[0] = is_p[1] = 0
for i in range(2, int(LIMIT**0.5) + 1):
    if is_p[i]:
        step = i
        start = i * i
        is_p[start:LIMIT+1:step] = bytearray(((LIMIT - start)//step + 1))
primes = [i for i in range(2, LIMIT + 1) if is_p[i]]

omega = array('b', [0]) * (LIMIT + 1)
for p in primes:
    for mult in range(p, LIMIT + 1, p):
        omega[mult] += 1

print('omega done', time.time() - t0, flush=True)

good = bytearray(LIMIT + 1)
for k in range(2, LIMIT + 1):
    good[k] = 1 if omega[k] > math.log(math.log(k)) else 0

# runs
runs = []
i = 2
while i <= LIMIT:
    if good[i]:
        j = i
        while j + 1 <= LIMIT and good[j + 1]:
            j += 1
        runs.append((i, j))
        i = j + 1
    else:
        i += 1

run_start = array('i', [0]) * (LIMIT + 1)
run_end = array('i', [0]) * (LIMIT + 1)
for (L, R) in runs:
    for k in range(L, R + 1):
        run_start[k] = L
        run_end[k] = R

import heapq
rows_out = {}
# We'll compare on the fly per n ranges; store a(n) for all? memory: 1e6 ints ~ 8MB in array
a_arr = array('b' if False else 'h', [0]) * (NMAX + 1)  # a(n) small, signed short
heap = []
run_idx = 0
nruns = len(runs)
for n in range(2, NMAX + 1):
    two_n = 2 * n
    while run_idx < nruns and runs[run_idx][1] <= two_n:
        L, R = runs[run_idx]
        heapq.heappush(heap, (-(R - L + 1), L, R))
        run_idx += 1
    while heap and heap[0][1] < n:
        heapq.heappop(heap)
    internal = -heap[0][0] if heap else 0
    left = (min(run_end[n], two_n) - n + 1) if good[n] else 0
    right = (two_n - max(run_start[two_n], n) + 1) if good[two_n] else 0
    a = internal
    if left > a: a = left
    if right > a: a = right
    a_arr[n] = a

print('a computed', time.time() - t0, flush=True)

# 1. OEIS prefix n=2..101
oeis = {}
oeis_path = ROOT / 'results' / 'oeis_b400378_2_101.txt'
with open(oeis_path) as f:
    for line in f:
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        parts = line.split()
        if len(parts) == 2:
            oeis[int(parts[0])] = int(parts[1])

mism = 0
for n in range(2, 102):
    if n in oeis and a_arr[n] != oeis[n]:
        mism += 1
        if mism <= 10:
            print('OEIS mismatch', n, a_arr[n], oeis[n])
print('OEIS prefix n=2..101 mismatches:', mism, 'of', len(oeis))

# 2. compare to 452 CSV n=102..5000
mism2 = 0
with open_csv(RESULTS / 'reference_452_102_5000.csv') as f:
    rdr = csv.reader(f)
    next(rdr)
    for row in rdr:
        n = int(row[0]); v = int(row[1])
        if a_arr[n] != v:
            mism2 += 1
            if mism2 <= 10:
                print('452 mismatch', n, a_arr[n], v)
print('vs 452 n=102..5000 mismatches:', mism2)

# 3. compare to 452b CSV n=5001..1e6
mism3 = 0
with open_csv(RESULTS / 'reference_452b_5001_1000000.csv.gz') as f:
    rdr = csv.reader(f)
    next(rdr)
    for row in rdr:
        n = int(row[0]); v = int(row[1])
        if a_arr[n] != v:
            mism3 += 1
            if mism3 <= 10:
                print('452b mismatch', n, a_arr[n], v)
print('vs 452b n=5001..1000000 mismatches:', mism3)

# 4. compare to 452c reference CSV n=1000001..5000000
mism4 = 0
with open_csv(RESULTS / 'reference_452c_1000001_5000000.csv.gz') as f:
    rdr = csv.reader(f)
    next(rdr)
    for row in rdr:
        n = int(row[0]); v = int(row[1])
        if a_arr[n] != v:
            mism4 += 1
            if mism4 <= 10:
                print('452c csv mismatch', n, a_arr[n], v)
print('vs 452c CSV n=1000001..5000000 mismatches:', mism4)

# 5. compare to new 452d CSV n=5000001..10000000
mism5 = 0
with open_csv(RESULTS / 'a_values_5000001_10000000.csv') as f:
    rdr = csv.reader(f)
    next(rdr)
    for row in rdr:
        n = int(row[0]); v = int(row[1])
        if a_arr[n] != v:
            mism5 += 1
            if mism5 <= 10:
                print('452d csv mismatch', n, a_arr[n], v)
print('vs new 452d CSV n=5000001..10000000 mismatches:', mism5)

# boundary ambiguity min diff
mindiff = 1e18; mink = None
for k in range(2, LIMIT + 1):
    diff = abs(omega[k] - math.log(math.log(k)))
    if diff < mindiff:
        mindiff = diff; mink = k
print('min boundary diff:', mindiff, 'at k=', mink, 'omega=', omega[mink])

# factorization sample for witness runs
def factor_omega(x):
    d = 2; factors = set()
    while d * d <= x:
        while x % d == 0:
            factors.add(d); x //= d
        d += 1 if d == 2 else 2
    if x > 1:
        factors.add(x)
    return len(factors)

import json as _json
wns = _json.load(open(RESULTS / 'witnesses_sample.json'))
runs_to_check = [(1332, 1360), (1039430, 1039452)] + [(w['witness_start'], w['witness_end']) for w in wns if w.get('witness_start')]
for (ws, we) in runs_to_check:
    ok = True
    for k in range(ws, we + 1):
        if factor_omega(k) != omega[k]:
            ok = False
            print('factor mismatch', k, factor_omega(k), omega[k])
    print(f'run [{ws},{we}] factorization check: {"OK" if ok else "FAIL"}')

# global max
gmax = max(a_arr[2:])
gidx = [n for n in range(2, NMAX + 1) if a_arr[n] == gmax]
print('global max', gmax, 'count', len(gidx), 'range', gidx[0], gidx[-1])

# save report
report = {
    'oeis_mismatches': mism,
    'vs_452_mismatches': mism2,
    'vs_452b_mismatches': mism3,
    'vs_452c_csv_mismatches': mism4,
    'vs_452d_csv_mismatches': mism5,
    'min_boundary_diff': mindiff,
    'min_boundary_k': mink,
    'global_max': int(gmax),
    'global_max_count': len(gidx),
    'global_max_first': gidx[0],
    'global_max_last': gidx[-1],
    'runtime_sec': round(time.time() - t0, 2),
}
with open(RESULTS / 'independent_check.json', 'w') as f:
    json.dump(report, f, indent=2)
print(json.dumps(report, indent=2))
assert mism == 0 and mism2 == 0 and mism3 == 0 and mism4 == 0 and mism5 == 0
print('DONE')
