#!/usr/bin/env python3
"""Consolidate exact h(n) results from the two parallel segments and compare
against published checkpoints. Usage: python3 code/consolidate.py results/"""
import csv
import json
import math
import os
import sys

R = sys.argv[1] if len(sys.argv) > 1 else "/home/alexis/Documentos/git/General/erdos/912/results"
SQRT2PI = math.sqrt(2 * math.pi)


def read_checkpoints(tag):
    p = os.path.join(R, f"checkpoints_{tag}.csv")
    out = {}
    if not os.path.exists(p):
        return out
    with open(p) as f:
        for line in f:
            if line.startswith("#") or line.startswith("n,"):
                continue
            parts = line.split()
            if len(parts) >= 2:
                out[int(parts[0])] = int(parts[1])
    return out


def read_records(tag):
    p = os.path.join(R, f"records_{tag}.csv")
    out = []
    if not os.path.exists(p):
        return out
    with open(p) as f:
        for line in f:
            if line.startswith("n,"):
                continue
            parts = line.split()
            if len(parts) >= 2:
                out.append((int(parts[0]), int(parts[1])))
    return out


def read_summary(tag):
    p = os.path.join(R, f"summary_{tag}.txt")
    out = {}
    if not os.path.exists(p):
        return out
    with open(p) as f:
        for line in f:
            if "=" in line:
                k, v = line.strip().split("=", 1)
                out[k] = v
    return out


def main():
    cps = {}
    for tag in ("A", "B", "N1", "N2"):
        cps.update(read_checkpoints(tag))
    # Independent Heyman-Miraj + Lehmer values (authoritative cross-check)
    indep = os.path.join(R, "new_values_independent.csv")
    independent = {}
    if os.path.exists(indep):
        with open(indep) as f:
            for row in csv.DictReader(f):
                independent[int(row["n"])] = int(row["h(n)"])
    for n, h in independent.items():
        if n not in cps:
            cps[n] = h
    checkpoints = []
    for n in sorted(cps):
        h = cps[n]
        L = math.sqrt(n / math.log(n))
        checkpoints.append({"n": n, "h": h, "c_n": h / L, "c_n_minus_sqrt2pi": h / L - SQRT2PI})

    # Global record list over the new exhaustive census [N1, N2]
    rec1 = read_records("N1")
    rec2 = read_records("N2")
    if rec1 and rec2:
        split_h = cps.get(rec1[-1][0] + 1, cps.get(172750000000, 0))
        records = list(rec1)
        cur = max(split_h, records[-1][1])
        for n, h in rec2:
            if h > cur:
                records.append((n, h))
                cur = h
    else:
        records = rec1 or rec2

    # Exact published-value checks performed with verify.cxx lehmer / h3
    ref_status = {}
    pubfile = os.path.join(R, "published_checks.csv")
    published_rows = []
    if os.path.exists(pubfile):
        with open(pubfile) as f:
            for row in csv.DictReader(f):
                n, hc, hp = int(row["n"]), int(row["h_computed"]), int(row["published_h"])
                published_rows.append(row)
                ref_status[f"published check n={n} ({row['source']})"] = {
                    "n": n, "published_h": hp, "computed_h": hc, "match": hc == hp}

    # Verify OEIS b-file (h3 run asserted all 10000 terms)
    oeis_ok = None
    h3_summary = os.path.join(R, "oeis_h3_summary.txt")
    if os.path.exists(h3_summary):
        with open(h3_summary) as f:
            for line in f:
                if line.startswith("oeis_terms_verified="):
                    oeis_ok = int(line.strip().split("=")[1]) == 10000

    runs = []
    for tag in ("N1", "N2"):
        p = os.path.join(R, f"runs_{tag}.txt")
        if os.path.exists(p):
            with open(p) as f:
                runs.extend(line.strip() for line in f if line.strip())

    independent_agreement = all(
        cps.get(n) == h for n, h in independent.items()
    )
    out = {
        "sqrt_2pi": SQRT2PI,
        "new_exhaustive_range": [165493254315, 180000000000],
        "checkpoints": checkpoints,
        "records": [{"n": n, "h": h} for n, h in records],
        "published_cross_checks": ref_status,
        "independent_new_values_agreement": independent_agreement,
        "oeis_10000_terms_verified": oeis_ok,
        "decreasing_runs_ge8": runs,
        "summaries": {t: read_summary(t) for t in ("A", "B", "N1", "N2") if read_summary(t)},
    }
    with open(os.path.join(R, "consolidated.json"), "w") as f:
        json.dump(out, f, indent=2)
    print(f"checkpoints={len(checkpoints)} records={len(records)} runs_ge8={len(runs)} oeis_ok={oeis_ok}")
    for c in checkpoints:
        if c["n"] >= 10**9 or c["n"] in (100000000, 110000000, 120000000):
            print(f"  n={c['n']:>15d}  h={c['h']:>9d}  c_n={c['c_n']:.6f}  c_n-sqrt2pi={c['c_n_minus_sqrt2pi']:+.6f}")
    print("published_cross_checks:")
    for k, v in ref_status.items():
        print(f"  {k}: {v['computed_h']} vs {v['published_h']} -> {v['match']}")
    if records:
        print(f"final record: h({records[-1][0]}) = {records[-1][1]}")


if __name__ == "__main__":
    main()
