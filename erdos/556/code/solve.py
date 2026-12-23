#!/usr/bin/env python3
"""Build the CNF for R_3(C_n) > N, solve it with CaDiCaL, log a DRAT proof,
check the proof with drat-trim, and independently verify SAT witnesses.

Usage:
  solve.py N n outdir [--extra extra.cnf] [--timeout SECONDS]

Artifacts written into outdir:
  r3_c{n}_N{N}.cnf          the CNF (SHA-256 logged)
  r3_c{n}_N{N}.drat         DRAT proof (UNSAT only)
  r3_c{n}_N{N}.cadical.log solver output
  r3_c{n}_N{N}.drat-trim.log proof check output
  r3_c{n}_N{N}.witness.json independently verified colouring (SAT only)
  r3_c{n}_N{N}.result.json small summary record
"""

import argparse
import hashlib
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ramsey556 as R  # noqa: E402

TOOLS = os.path.abspath(os.path.join(HERE, "..", "..", "tools", "bin"))
CADICAL = os.path.join(TOOLS, "cadical")
DRATTRIM = os.path.join(TOOLS, "drat-trim")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("N", type=int)
    ap.add_argument("n", type=int)
    ap.add_argument("outdir")
    ap.add_argument("--extra", default=None,
                    help="file with extra clauses (one clause per line), "
                         "each line: literals then 0")
    ap.add_argument("--sym", default="none",
                    help="sound symmetry-breaking mode: none, sort, or "
                         "fixed:r1,r2,r3 (complete case split; see "
                         "ramsey556.symmetry_clauses)")
    ap.add_argument("--timeout", type=float, default=None)
    ap.add_argument("--comment", default="")
    args = ap.parse_args()

    N, n = args.N, args.n
    os.makedirs(args.outdir, exist_ok=True)
    base = os.path.join(args.outdir, "r3_c%d_N%d" % (n, N))
    cnf = base + ".cnf"
    drat = base + ".drat"
    clog = base + ".cadical.log"
    tlog = base + ".drat-trim.log"
    wjson = base + ".witness.json"
    rjson = base + ".result.json"

    extra = list(R.symmetry_clauses(N, args.sym))
    if args.extra:
        with open(args.extra, encoding="ascii") as f:
            for line in f:
                line = line.split("#")[0].strip()
                if not line:
                    continue
                lits = [int(x) for x in line.split()]
                assert lits[-1] == 0
                extra.append(tuple(lits[:-1]))

    t0 = time.time()
    nv, nc = R.write_cnf(N, n, cnf, extra_clauses=extra,
                         header_comment=args.comment or None)
    enc_seconds = time.time() - t0
    print("CNF %s: %d vars, %d clauses (%.1fs)" % (cnf, nv, nc, enc_seconds))

    cmd = [CADICAL, "--binary=false", "-q", cnf, drat]
    t0 = time.time()
    with open(clog, "w", encoding="ascii") as logf:
        try:
            proc = subprocess.run(cmd, stdout=logf, stderr=subprocess.STDOUT,
                                  timeout=args.timeout)
            rc = proc.returncode
        except subprocess.TimeoutExpired:
            rc = None
    solve_seconds = time.time() - t0

    rec = {
        "N": N, "n": n,
        "cnf": os.path.basename(cnf),
        "cnf_vars": nv, "cnf_clauses": nc,
        "cnf_sha256": sha256(cnf),
        "extra_clauses": len(extra),
        "symmetry": args.sym,
        "solver": "cadical 3.1.1",
        "cmd": " ".join(cmd),
        "seconds": round(solve_seconds, 1),
        "status": None,
    }

    if rc is None:
        rec["status"] = "timeout"
    elif rc == 10:
        rec["status"] = "sat"
        # decode the witness printed by cadical
        lits = []
        with open(clog, encoding="ascii") as f:
            for line in f:
                line = line.strip()
                if line.startswith("v"):
                    lits.extend(int(t) for t in line[1:].split() if int(t) != 0)
        mat = R.colouring_from_model(N, lits)
        classes = R.colour_classes(N, mat)
        witness = R.verify_colouring(N, n, classes)
        if witness is not None:
            rec["status"] = "sat-but-invalid"
            rec["witness_problem"] = str(witness)
        else:
            rec["witness_sha256"] = sha256(wjson) if os.path.exists(wjson) else None
            R.write_colouring(wjson, N, n, classes,
                              note="model of %s, independently verified"
                                   % os.path.basename(cnf))
            rec["witness"] = os.path.basename(wjson)
            rec["witness_sha256"] = sha256(wjson)
        # the proof file is meaningless for SAT
        if os.path.exists(drat):
            os.remove(drat)
    elif rc == 20:
        rec["status"] = "unsat"
        with open(tlog, "w", encoding="ascii") as logf:
            proc2 = subprocess.run([DRATTRIM, cnf, drat],
                                  stdout=logf, stderr=subprocess.STDOUT,
                                  timeout=args.timeout)
        txt = open(tlog, encoding="ascii", errors="replace").read()
        rec["drat_trim_verified"] = "s VERIFIED" in txt
        rec["drat_trim_rc"] = proc2.returncode
        rec["drat_sha256"] = sha256(drat)
        rec["drat_bytes"] = os.path.getsize(drat)
    else:
        rec["status"] = "error"
        rec["returncode"] = rc

    with open(rjson, "w", encoding="ascii") as f:
        json.dump(rec, f, indent=1, sort_keys=True)
        f.write("\n")
    print(json.dumps(rec, indent=1, sort_keys=True))


if __name__ == "__main__":
    main()
