#!/usr/bin/env python3
"""Decide the 16 counterexample profiles for n = 9 with the anchored B&B.

For every gauge orbit of cases compatible with a profile and every distinct
assignment of the profile's three non-diameter multiplicities to the three
classes, run the exact branch and bound anchored.py.  A profile is DECIDED
impossible when every case/assignment is pruned; a case is OPEN when a box
of width 2^-eps survives (or the node cap is hit).
"""
import json
import os
import pickle
import sys
import time
from itertools import permutations
from multiprocessing import Pool

import anchored as A
import cases_n9 as C

CAP = 200000
EPS = 40
CACHE = "cases.pkl"


def assignments(prof):
    return sorted(set(permutations(prof[:3])))


def load_cases():
    if os.path.exists(CACHE):
        with open(CACHE, "rb") as f:
            return pickle.load(f)
    seen = C.enumerate_cases()
    with open(CACHE, "wb") as f:
        pickle.dump(seen, f)
    return seen


def run_task(task):
    case, prof, perm, cap, eps = task
    counts = (perm[0], perm[1], perm[2], prof[3])
    t0 = time.time()
    nodes, surv = A.bb_case(list(case), counts, cap=cap, eps_bits=eps)
    if surv is None:
        status = "cap"
    elif surv:
        status = "survivor"
    else:
        status = "pruned"
    return (prof, case, perm, nodes, status, time.time() - t0)


def main():
    only = None
    if len(sys.argv) > 1:
        only = tuple(int(t) for t in sys.argv[1].split(","))
    cap = CAP
    eps = EPS
    for a in sys.argv[1:]:
        if a.startswith("--cap="):
            cap = int(a.split("=")[1])
        if a.startswith("--eps="):
            eps = int(a.split("=")[1])
    t0 = time.time()
    seen = load_cases()
    bk = C.bucket(seen)
    print(f"cases: {len(seen)}  ({time.time()-t0:.1f}s)", flush=True)
    profs = [only] if only else sorted(bk, reverse=True)
    out = {}
    for prof in profs:
        tasks = []
        for case, bv in bk[prof]:
            for perm in assignments(prof):
                tasks.append((case, prof, perm, cap, eps))
        t1 = time.time()
        with Pool(min(16, os.cpu_count() or 1)) as pool:
            res = pool.map(run_task, tasks, chunksize=8)
        tally = {"pruned": 0, "survivor": 0, "cap": 0}
        nodes = 0
        open_cases = []
        for (p, case, perm, nd, status, dt) in res:
            tally[status] += 1
            nodes += nd
            if status != "pruned":
                open_cases.append({"case": case, "perm": perm, "nodes": nd,
                                   "status": status})
        out[str(prof)] = {"cases": len(bk[prof]), "runs": len(tasks),
                     "tally": tally, "nodes": nodes,
                     "seconds": round(time.time() - t1, 1),
                     "open": open_cases}
        print(f"{prof}: cases={len(bk[prof])} runs={len(tasks)} "
              f"pruned={tally['pruned']} survivor={tally['survivor']} "
              f"cap={tally['cap']} nodes={nodes} {time.time()-t1:.1f}s",
              flush=True)
    with open(f"results_{'one' if only else 'all'}.json", "w") as f:
        json.dump(out, f, indent=1)
    print(f"total {time.time()-t0:.1f}s", flush=True)


if __name__ == "__main__":
    main()
