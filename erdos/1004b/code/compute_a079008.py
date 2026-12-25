#!/usr/bin/env python3
"""Exact A079008 computation via Euler phi sieve to N."""
import time, sys, json, array, os

N = int(sys.argv[1]) if len(sys.argv) > 1 else 10_000_000
t0 = time.time()
# exact phi sieve using compact unsigned 32-bit array
phi = array.array('I', range(N + 1))
for i in range(2, N + 1):
    if phi[i] == i:  # i is prime
        step = i
        for j in range(i, N + 1, step):
            phi[j] -= phi[j] // i
t_sieve = time.time() - t0
print("sieve_done", round(t_sieve, 3), "N", N, file=sys.stderr, flush=True)

# sliding-window distinctness scan
pos = {}
r = 1
# a(n) table: smallest k with run>=n (1-indexed n)
maxrun = 0
maxrun_k = None
maxrun_exact = 0  # run fully inside bound (not truncated by sieve end)
maxrun_exact_k = None
records = []  # (k, runlen) new maxima
a = {}  # n -> k
next_n = 1
truncated_runs = 0
# We don't store full run array to save memory; process per k.
t1 = time.time()
for l in range(1, N + 1):
    if r < l:
        r = l
        pos.clear()
    while r <= N and phi[r] not in pos:
        pos[phi[r]] = r
        r += 1
    runlen = r - l
    # exact only if window fully within bound
    exact = (l + runlen - 1 <= N) and (r <= N + 1) and not (r == N + 1 and l + runlen - 1 > N)
    # Actually runlen truncated if r hit N+1 before duplicate
    truncated = (r == N + 1) and (l + runlen - 1 == N)  # reached end without duplicate
    # simpler: truncated if r==N+1 and no duplicate forced stop
    if r == N + 1 and runlen == N + 1 - l:
        # could be truncated (no duplicate found by end)
        truncated = True
    else:
        truncated = False
    if truncated:
        truncated_runs += 1
    else:
        if runlen > maxrun_exact:
            maxrun_exact = runlen
            maxrun_exact_k = l
    if runlen > maxrun:
        maxrun = runlen
        maxrun_k = l
        records.append((l, runlen))
    # update a(n)
    if not truncated or True:
        # assign a(n) only if fully exact window
        if l + (next_n - 1) <= N:
            # we can assign while next_n <= runlen and l+next_n-1<=N
            while next_n <= runlen and l + next_n - 1 <= N:
                if next_n not in a:
                    a[next_n] = l
                next_n += 1
    # remove phi[l]
    if phi[l] in pos and pos[phi[l]] == l:
        del pos[phi[l]]
t_scan = time.time() - t1
print("scan_done", round(t_scan, 3), "maxrun", maxrun, "at", maxrun_k, file=sys.stderr, flush=True)
print("maxrun_exact", maxrun_exact, "at", maxrun_exact_k, "truncated_runs", truncated_runs, file=sys.stderr, flush=True)
print("max_n_resolved", next_n - 1, file=sys.stderr, flush=True)

# write results
out_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results")
os.makedirs(out_dir, exist_ok=True)
# full table
with open(os.path.join(out_dir, "a079008_values.tsv"), "w") as f:
    f.write("n\tk\n")
    for n in sorted(a):
        f.write(f"{n}\t{a[n]}\n")
# max run witness file
with open(os.path.join(out_dir, "max_run.txt"), "w") as f:
    f.write(f"maxrun_truncated={maxrun} at k={maxrun_k}\n")
    f.write(f"maxrun_exact={maxrun_exact} at k={maxrun_exact_k}\n")
    f.write(f"truncated_runs={truncated_runs}\n")
    f.write(f"max_n_resolved={next_n-1}\n")
with open(os.path.join(out_dir, "record_runs.tsv"), "w") as f:
    f.write("k\trunlen\n")
    for k, rl in records:
        f.write(f"{k}\t{rl}\n")
# json summary
summary = {
    "N": N,
    "sieve_seconds": round(t_sieve, 3),
    "scan_seconds": round(t_scan, 3),
    "maxrun_truncated": maxrun,
    "maxrun_truncated_k": maxrun_k,
    "maxrun_exact": maxrun_exact,
    "maxrun_exact_k": maxrun_exact_k,
    "truncated_runs": truncated_runs,
    "max_n_resolved": next_n - 1,
    "num_a": len(a),
}
with open(os.path.join(out_dir, "summary.json"), "w") as f:
    json.dump(summary, f, indent=2)
print(json.dumps(summary))
