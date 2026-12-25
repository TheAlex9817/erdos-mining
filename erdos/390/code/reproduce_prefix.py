#!/usr/bin/env python3
"""Recompute published prefix values with the same exact solver.

Modes:
  small  : n=3..168 (OEIS A193429 prefix).  n=0,1,2 are special values.
  large  : published large checkpoints (Savina review and Balsa submission).
Writes results/prefix_small.tsv and/or results/prefix_large.tsv.
"""
import os, sys, time, math, json
from fractions import Fraction
S = None

def _load_solver():
    global S
    if S is None:
        import importlib
        S = importlib.import_module('solve_exact')

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, "results")


def verify_witness(n, f, sel, spf):
    primes = [p for p in range(2, n + 1) if spf[p] == p]
    assert len(sel) == len(set(sel)) and all(n < j <= f for j in sel) and max(sel) == f
    tot = {p: 0 for p in primes}
    for j in sel:
        for p, c in S.factor(j, spf).items():
            assert p <= n
            tot[p] += c
    for p in primes:
        assert tot[p] == S.vp_fact(n, p)
    return len(sel)


def small():
    _load_solver()
    rows = [(0, 1), (1, 0), (2, 0)]
    spf = S.spf_upto(500)
    for n in range(3, 169):
        t0 = time.time()
        lo, hi = n, 400  # guaranteed upper bracket for this small prefix
        # prove lo infeasible is trivial: no integer in (n,n]
        while hi - lo > 1:
            mid = (lo + hi) // 2
            r, xs, tm = S.milp_feasible(n, mid, spf, tlim=60)
            if r.status == 0:
                hi = mid
            elif r.status == 2:
                lo = mid
            else:
                raise RuntimeError(f"small MILP status {r.status} at n={n} M={mid}")
        r, xs, tm = S.milp_feasible(n, hi, spf, tlim=60)
        assert r.status == 0
        sel = sorted(xs[j] for j in range(len(xs)) if r.x[j] > 0.5)
        verify_witness(n, hi, sel, spf)
        rows.append((n, hi))
        print(f"small n={n} f={hi} t={time.time()-t0:.3f}s", flush=True)
    with open(os.path.join(OUT, "prefix_small.tsv"), "w") as fh:
        fh.write("n\tf_n\n")
        for n, v in rows:
            fh.write(f"{n}\t{v}\n")
    print(f"wrote prefix_small.tsv rows={len(rows)}", flush=True)


def large_one(n, spf, tlim):
    tstart = time.time()
    M, lo = S.find_lp_threshold(n, spf, verbose=True)
    print(f"  large n={n} LP threshold={M} elapsed={time.time()-tstart:.1f}s", flush=True)
    cur = M
    lower = None
    while True:
        r, xs, tm = S.milp_feasible(n, cur, spf, tlim=tlim, verbose=True)
        if r.status == 0:
            f = cur
            break
        if r.status == 2:
            if lower is None:
                lower = f"proved_infeasible_MILP_at_{cur}"
            else:
                lower += f";proved_infeasible_at_{cur}"
            cur += 1
            if cur > M + 20:
                raise RuntimeError(f"gap too large n={n}")
            continue
        raise RuntimeError(f"MILP status {r.status} n={n} M={cur}")
    sel = sorted(xs[j] for j in range(len(xs)) if r.x[j] > 0.5)
    sz = verify_witness(n, f, sel, spf)
    lower_status = lower if lower else "dual_certifiable"
    if lower is None:
        y, D, pr, lpobj = S.dual_certificate(n, f, spf, verbose=True)
        lower_status = f"LP_dual_D={D}"
        cert = {"n": n, "f": f, "witness": sel, "primes": pr,
                "dual_y": [[y[i].numerator, y[i].denominator] for i in range(len(pr))],
                "D": [D.numerator, D.denominator], "lp_obj_float": float(lpobj),
                "method": "prefix recomputation"}
        pdir = os.path.join(OUT, "prefix_certs")
        os.makedirs(pdir, exist_ok=True)
        json.dump(cert, open(os.path.join(pdir, f"cert390-{n}.json"), "w"),
                  separators=(",", ":"))
    print(f"DONE_PREFIX n={n} f={f} witness={sz} lower={lower_status} total={time.time()-tstart:.1f}s", flush=True)
    return n, f, sz, lower_status


def large():
    _load_solver()
    checkpoints = [500,1000,1500,2000,2500,3000,4000,5000,6000,7000,8000,9000,10000,15000]
    spf = S.spf_upto(2 * max(checkpoints) + 2000)
    tlim = int(os.environ.get("PREFIX_MILP_TLIM", "600"))
    rows = []
    for n in checkpoints:
        rows.append(large_one(n, spf, tlim))
        with open(os.path.join(OUT, "prefix_large.tsv"), "w") as fh:
            fh.write("n\tf_n\twitness_size\tlower_status\n")
            for r in rows:
                fh.write(f"{r[0]}\t{r[1]}\t{r[2]}\t{r[3]}\n")
    print("wrote prefix_large.tsv", flush=True)


def merge():
    # merge OEIS small table with large table into the single prefix table checked by verify.py
    ref = {}
    for line in open(os.path.join(OUT, "reference_published.tsv")):
        if line.startswith("source") or not line.strip():
            continue
        src, n, v = line.strip().split("\t")
        n = int(n)
        if src == "OEIS_A193429":
            ref[n] = (int(v), "OEIS_A193429")
    small_map = {}
    for line in open(os.path.join(OUT, "prefix_small.tsv")):
        if line.startswith("n\t"):
            continue
        n, v = map(int, line.split())
        small_map[n] = v
    large_map = {}
    for line in open(os.path.join(OUT, "prefix_large.tsv")):
        if line.startswith("n\t"):
            continue
        parts = line.rstrip("\n").split("\t")
        large_map[int(parts[0])] = int(parts[1])
    rows = []
    for n in range(169):
        rows.append((n, small_map[n], "OEIS_A193429"))
    for n in sorted(large_map):
        rows.append((n, large_map[n], "published_checkpoint"))
    with open(os.path.join(OUT, "prefix_recompute.tsv"), "w") as fh:
        fh.write("n\tf_n\tsource\n")
        for n, v, src in rows:
            fh.write(f"{n}\t{v}\t{src}\n")
    print(f"wrote prefix_recompute.tsv rows={len(rows)}", flush=True)


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    if mode in ("small", "all"):
        small()
    if mode in ("large", "all"):
        large()
    if mode in ("merge", "all"):
        merge()
