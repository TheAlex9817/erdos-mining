#!/usr/bin/env python3
"""Two-process disjoint-interval exact search for A386620 / Erdos #451.

Usage: parallel_search.py N FLOOR UPPER [workers] [logdir]
Searches (FLOOR, UPPER] by splitting into disjoint numeric intervals and
running one solver process per interval. Reports the smallest valid N found,
or NONE (proving a(N) > UPPER when FLOOR >= a(N-1)).
"""
import os, subprocess, sys, time, concurrent.futures
from pathlib import Path

SOL = str(Path(__file__).resolve().parent / 'solver')

def main():
    n = int(sys.argv[1]); floor = int(sys.argv[2]); upper = int(sys.argv[3])
    workers = int(sys.argv[4]) if len(sys.argv) > 4 else 2
    logdir = Path(sys.argv[5]) if len(sys.argv) > 5 else Path('/tmp/opencode/451')
    logdir.mkdir(parents=True, exist_ok=True)
    span = upper - floor
    assert span > 0 and floor >= 2 * n
    # equal-value split into `workers` disjoint intervals (floor, b1], (b1, b2], ...
    bounds = [floor + (span * i) // workers for i in range(workers + 1)]
    bounds = sorted(set(bounds))
    intervals = [(bounds[i], bounds[i + 1]) for i in range(len(bounds) - 1)]
    print(f'N={n} floor={floor} upper={upper} intervals={intervals}', flush=True)

    def work(iv):
        A, B = iv
        cmd = ['nice', '-n', '10', SOL, str(n), str(A), str(B + 1), 'range', str(A), str(B)]
        logf = logdir / f'range_{n}_{A}_{B}.log'
        t0 = time.time()
        with logf.open('w') as fh:
            p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        secs = time.time() - t0
        out = p.stdout.strip()
        (logdir / f'range_{n}_{A}_{B}.out').write_text(out + '\n')
        return iv, p.returncode, out, secs

    t0 = time.time()
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as ex:
        results = list(ex.map(work, intervals))
    found = []
    for iv, rc, out, secs in results:
        print(f'interval {iv}: rc={rc} secs={secs:.2f} out={out}', flush=True)
        if rc != 0: raise RuntimeError(f'worker failed on {iv}')
        parts = out.split()
        if parts[0] == 'FOUND': found.append((int(parts[1]), iv))
    if found:
        val, iv = min(found)
        print(f'MIN_FOUND {val} in {iv} wall={time.time()-t0:.2f}', flush=True)
    else:
        print(f'NONE_ALL wall={time.time()-t0:.2f} => a({n}) > {upper}', flush=True)

if __name__ == '__main__':
    main()
