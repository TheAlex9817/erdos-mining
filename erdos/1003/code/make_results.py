#!/usr/bin/env python3
"""Build human- and machine-readable result tables from solver outputs."""
import json
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, "results")
sys.path.insert(0, os.path.join(ROOT, "independent_verification"))
import verify as V  # noqa: E402


def fmt_factor(f):
    parts = []
    for p in sorted(f):
        e = f[p]
        parts.append(str(p) if e == 1 else f"{p}^{e}")
    return "*".join(parts) if parts else "1"


def kernel_cert(n):
    fR = V.factor_exact(n)
    fS = V.factor_exact(n + 1)
    R = V.rad_from_factor(fR)
    S = V.rad_from_factor(fS)
    pR = math.prod(p - 1 for p in fR)
    pS = math.prod(p - 1 for p in fS)
    g = math.gcd(pR, pS)
    u = pR // g
    v = pS // g
    ok = (n == R * v and n + 1 == S * u and S * u - R * v == 1)
    return R, S, pR, pS, g, u, v, ok


def main():
    prim = json.load(open(os.path.join(RES, "primary_1e85.json")))
    ind = json.load(open(os.path.join(RES, "independent_band_80_85.json")))
    pmap = {r["rad"]: r for r in prim["results"]}
    imap = {r["rad"]: r for r in ind["results"]}
    N80, N85 = 10 ** 80, 10 ** 85

    rad_rows = []
    summary_rads = []
    solutions = set()
    hit_rows = []

    for T, ps in V.RADS:
        phiT = math.prod(p - 1 for p in ps)
        fac = V.factor_exact(phiT)
        strip = sorted([p for p in fac if p not in ps])
        c80 = V.count_lattice(ps, N80)
        c85 = V.count_lattice(ps, N85)
        pr = pmap[T]
        ir = imap[T]
        rad_rows.append((T, "*".join(map(str, ps)), phiT, ",".join(map(str, strip)),
                         c80, c85, pr["candidates"], len(pr["hits"]),
                         ir["tested_candidates"], len(ir["hits"])))

        for o, sgn in pr["hits"]:
            O = int(o)
            E = O + sgn
            pO = V.phi_exact(O)
            pE = V.phi_exact(E)
            eq = (pO == pE)
            if eq:
                solutions.add(min(O, E))
            hit_rows.append(("primary_base2", T, O, sgn, E, pO, pE, "yes" if eq else "no"))
        for o, sgn in ir["hits"]:
            O = int(o)
            E = O + sgn
            pO = V.phi_exact(O)
            pE = V.phi_exact(E)
            eq = (pO == pE)
            if eq:
                solutions.add(min(O, E))
            hit_rows.append(("independent_base3_band", T, O, sgn, E, pO, pE, "yes" if eq else "no"))

        summary_rads.append({
            "rad": T, "primes": list(ps), "phi_T": phiT,
            "strip_primes": strip,
            "candidates_1e80": c80, "candidates_1e85": c85,
            "primary_candidates": pr["candidates"],
            "primary_hits": len(pr["hits"]),
            "indep_band_candidates": ir["tested_candidates"],
            "indep_band_hits": len(ir["hits"]),
        })

    with open(os.path.join(RES, "radicals.tsv"), "w") as fh:
        fh.write("rad\tprimes\tphi_T\tstrip_primes\tcands_1e80\tcands_1e85\t"
                 "primary_cands\thits_primary\tindep_band_cands\thits_indep_band\n")
        for row in rad_rows:
            fh.write("\t".join(map(str, row)) + "\n")

    with open(os.path.join(RES, "hits.tsv"), "w") as fh:
        fh.write("source\trad\tO\tsign\tE\tphi_O\tphi_E\ttotients_equal\n")
        for row in sorted(hit_rows):
            fh.write("\t".join(map(str, row)) + "\n")

    sol_rows = []
    with open(os.path.join(RES, "solutions.tsv"), "w") as fh:
        fh.write("n\tO\tE\trad_O\tO_factor\tE_factor\tphi\tR\tS\tg\tu\tv\tkernel_ok\n")
        for n in sorted(solutions):
            O = n if n % 2 == 1 else n + 1
            E = n + 1 if O == n else n
            fO = V.factor_exact(O)
            fE = V.factor_exact(E)
            ph = V.phi_from_factor(fO)
            R, S, pR, pS, g, u, v, ok = kernel_cert(n)
            if not ok:
                raise SystemExit(f"kernel cert failed n={n}")
            row = (n, O, E, V.rad_from_factor(fO), fmt_factor(fO), fmt_factor(fE),
                   ph, R, S, g, u, v, "yes")
            sol_rows.append(row)
            fh.write("\t".join(map(str, row)) + "\n")

    summary = {
        "problem": 1003,
        "claim_level": "partial",
        "extension_scope": "omega(O)=4, 5 !| O",
        "previous_frontier_bound_O": "10^80",
        "new_bound_O": "10^85",
        "radicals": summary_rads,
        "total_candidates_1e80": sum(r["candidates_1e80"] for r in summary_rads),
        "total_candidates_1e85": sum(r["candidates_1e85"] for r in summary_rads),
        "total_primary_hits": sum(r["primary_hits"] for r in summary_rads),
        "total_indep_band_hits": sum(r["indep_band_hits"] for r in summary_rads),
        "solutions_n": sorted(solutions),
        "no_new_solutions_in": "(7378371, 10^85]",
    }
    with open(os.path.join(RES, "summary.json"), "w") as fh:
        json.dump(summary, fh, indent=2)
        fh.write("\n")

    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
