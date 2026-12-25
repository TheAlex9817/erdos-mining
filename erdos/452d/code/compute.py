import math, time, json, os, tempfile, heapq
from pathlib import Path
from array import array

ROOT = Path(__file__).resolve().parents[1]
SCRATCH = Path(os.environ.get('SCRATCH_DIR') or tempfile.mkdtemp(prefix='erdos452b_'))
SCRATCH.mkdir(parents=True, exist_ok=True)
RESULTS = ROOT / 'results'
RESULTS.mkdir(parents=True, exist_ok=True)
NMAX = 10000000
LIMIT = 2 * NMAX

t0 = time.time()

# Linear sieve for omega (distinct prime factors) up to LIMIT
omega = array('b', [0]) * (LIMIT + 1)
spf = array('i', [0]) * (LIMIT + 1)
primes = []
for i in range(2, LIMIT + 1):
    if spf[i] == 0:
        spf[i] = i
        primes.append(i)
        omega[i] = 1
    for p in primes:
        if p > spf[i] or i * p > LIMIT:
            break
        spf[i * p] = p
        omega[i * p] = omega[i] if p == spf[i] else omega[i] + 1

print('sieve done', time.time() - t0, flush=True)

# good[k]: omega(k) > ln(ln(k)), strict
good = bytearray(LIMIT + 1)
for k in range(2, LIMIT + 1):
    good[k] = 1 if omega[k] > math.log(math.log(k)) else 0

# maximal runs of consecutive good integers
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

print('runs', len(runs), 'done', time.time() - t0, flush=True)

# compute a(n) for n=2..NMAX using heap of runs with R<=2n, L>=n (lazy)
rows = []
nmin_new = None
nmax_new = None
amin_new = None
amax_new = None
global_max = 0
global_max_ns = []
record_events = []  # n where a(n) exceeds previous global max
heap = []
run_idx = 0
nruns = len(runs)

for n in range(2, NMAX + 1):
    two_n = 2 * n
    while run_idx < nruns and runs[run_idx][1] <= two_n:
        L, R = runs[run_idx]
        heapq.heappush(heap, (-(R - L + 1), L, R))
        run_idx += 1
    # heap entries: (neglen, L, R); pop runs whose L < n
    while heap and heap[0][1] < n:
        heapq.heappop(heap)
    internal = -heap[0][0] if heap else 0
    left = (min(run_end[n], two_n) - n + 1) if good[n] else 0
    right = (two_n - max(run_start[two_n], n) + 1) if good[two_n] else 0
    a = internal if internal > left else left
    if right > a:
        a = right

    if n >= 5000001:
        rows.append(f"{n},{a}")
        if amin_new is None or a < amin_new:
            amin_new = a
        if amax_new is None or a > amax_new:
            amax_new = a
        if nmin_new is None:
            nmin_new = n
        nmax_new = n

    if a > global_max:
        global_max = a
        global_max_ns = [n]
        record_events.append((n, a))
    elif a == global_max:
        global_max_ns.append(n)

print('compute done', time.time() - t0, flush=True)
print('new range', nmin_new, nmax_new, 'min', amin_new, 'max', amax_new, flush=True)
print('global max', global_max, 'num indices', len(global_max_ns), flush=True)

# write CSV
out_csv = RESULTS / 'a_values_5000001_10000000.csv'
with open(out_csv, 'w') as f:
    f.write('n,a_n\n')
    f.write('\n'.join(rows))
    f.write('\n')
print('csv written', out_csv, flush=True)

# summary
summary = {
    'NMAX': NMAX,
    'LIMIT': LIMIT,
    'new_range': [5000001, 10000000],
    'new_min': amin_new,
    'new_max': amax_new,
    'global_max_full_2_10000000': global_max,
    'global_max_indices_count': len(global_max_ns),
    'global_max_indices_first': global_max_ns[:50],
    'global_max_indices_last': global_max_ns[-50:],
    'record_events': record_events,
    'num_runs': len(runs),
    'runtime_sec': round(time.time() - t0, 2),
}
with open(RESULTS / 'summary.json', 'w') as f:
    json.dump(summary, f, indent=2)
print('summary written', flush=True)

# store global max indices compressed as ranges
def compress_indices(idx):
    if not idx:
        return []
    ranges = []
    start = prev = idx[0]
    for x in idx[1:]:
        if x == prev + 1:
            prev = x
        else:
            ranges.append([start, prev])
            start = prev = x
    ranges.append([start, prev])
    return ranges
with open(RESULTS / 'global_max_indices_ranges.json', 'w') as f:
    json.dump({'value': global_max, 'ranges': compress_indices(global_max_ns)}, f, indent=2)
print('done', flush=True)
