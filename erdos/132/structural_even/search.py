#!/usr/bin/env python3
"""Driver: exact lens search for Erdos #132, even n = 2k.

Usage:
  python3 search.py k [cap] [eps_bits] [cm] [maxcases]

For each gauge class of lens cases (enumerate_cases) runs the exact
branch and bound of lens.py with target profile (1, n+1, ..., n+1)
(n = 2k points, diameter class exactly 1 pair, every other class n+1).
Prints a line per survivor or capped case and a final summary.
"""
import sys, time
import lens

def run(k, cap=200000, eps_bits=40, want_cm=False, maxcases=None):
    t0 = time.time()
    n = 2*k
    target = [n+1]*(k-1)
    cases = lens.enumerate_cases(k, target=target)
    print(f"k={k} n={n} cases={len(cases)} cap={cap} eps_bits={eps_bits} cm={want_cm}", flush=True)
    if maxcases is not None: cases = cases[:maxcases]
    root_surv = 0; nodes_tot = 0; caps = 0; surv_cases = 0
    for ci, c in enumerate(cases):
        items = list(c)
        nodes, surv = lens.bb_case(items, target, cap=cap, eps_bits=eps_bits, want_cm=want_cm)
        nodes_tot += nodes
        if surv is None:
            caps += 1
            print(f"case {ci}: CAP nodes={nodes}", flush=True)
        elif surv:
            surv_cases += 1
            print(f"case {ci}: SURVIVORS {len(surv)} nodes={nodes} items={c}", flush=True)
            for b in surv[:3]:
                print("   box", [(x[0]/lens.D, x[1]/lens.D) for x in b], flush=True)
        if ci % 100 == 99:
            el = time.time()-t0
            print(f"progress {ci+1}/{len(cases)} nodes={nodes_tot} caps={caps} surv={surv_cases} {el:.0f}s", flush=True)
    el = time.time()-t0
    print(f"SUMMARY k={k} cases={len(cases)} nodes={nodes_tot} caps={caps} survivor_cases={surv_cases} elapsed={el:.1f}s", flush=True)
    return caps, surv_cases

if __name__ == "__main__":
    k = int(sys.argv[1])
    cap = int(sys.argv[2]) if len(sys.argv) > 2 else 200000
    eps_bits = int(sys.argv[3]) if len(sys.argv) > 3 else 40
    want_cm = len(sys.argv) > 4 and sys.argv[4] == "cm"
    maxcases = int(sys.argv[5]) if len(sys.argv) > 5 else None
    run(k, cap, eps_bits, want_cm, maxcases)
