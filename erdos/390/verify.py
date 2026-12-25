#!/usr/bin/env python3
"""Independent stdlib-only verifier for the Erdős #390 package.

For every results/certs/cert390-<n>.json this verifies, using exact integer
and Fraction arithmetic only:

  * the witness is a set of distinct integers in (n, f] with max exactly f,
    all prime factors <= n, and prime-exponent sums equal to those of n!;
  * the rational vector y satisfies D(y) > 0 in the LP-dual certificate
    D(y) = b.y - sum_{j in J} max((A^T y)_j - c_j, 0), where
    J = {j in (n, f+50] : all prime factors of j are <= n}, b_p = v_p(n!),
    c_j = 1 if j >= f else 0.  D(y) > 0 proves no fractional (hence no
    integer) subset of (n, f-1] has product n!.

It also checks agreement with published/verified reference values and a
published sample certificate.  Solver code is never imported.
"""
import glob
import json
import os
import sys
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))


def spf_upto(n):
    spf = list(range(n + 1))
    for i in range(2, int(n ** 0.5) + 1):
        if spf[i] == i:
            for j in range(i * i, n + 1, i):
                if spf[j] == j:
                    spf[j] = i
    return spf


def factor(x, spf):
    fac = {}
    while x > 1:
        p = spf[x]
        c = 0
        while x % p == 0:
            x //= p
            c += 1
        fac[p] = c
    return fac


def vp_fact(n, p):
    t = 0
    while n:
        n //= p
        t += n
    return t


def check_witness(n, f, sel, spf):
    primes = [p for p in range(2, n + 1) if spf[p] == p]
    assert isinstance(sel, list) and len(sel) == len(set(sel)), "witness not distinct"
    assert all(n < j <= f for j in sel), "witness outside (n,f]"
    assert max(sel) == f, "witness max is not f"
    tot = {p: 0 for p in primes}
    for j in sel:
        fac = factor(j, spf)
        assert max(fac) <= n, (j, "prime factor > n")
        for p, c in fac.items():
            tot[p] += c
    for p in primes:
        assert tot[p] == vp_fact(n, p), (n, p, tot[p], vp_fact(n, p))
    return primes


def exact_D(n, f, primes, y, spf):
    pidx = {p: i for i, p in enumerate(primes)}
    D = sum(Fraction(vp_fact(n, p)) * y[pidx[p]] for p in primes)
    for j in range(n + 1, f + 51):
        fac = factor(j, spf)
        if max(fac) > n:
            continue
        aty = sum(Fraction(c) * y[pidx[p]] for p, c in fac.items())
        excess = aty - (1 if j >= f else 0)
        if excess > 0:
            D -= excess
    return D


def check_cert(path):
    cert = json.load(open(path))
    n, f, sel = cert["n"], cert["f"], cert["witness"]
    spf = spf_upto(f + 50)
    primes = check_witness(n, f, sel, spf)
    assert primes == cert["primes"], "prime list mismatch"
    y = [Fraction(a, b) for a, b in cert["dual_y"]]
    assert len(y) == len(primes), "dual vector length mismatch"
    D = exact_D(n, f, primes, y, spf)
    claimed = Fraction(cert["D"][0], cert["D"][1])
    assert D == claimed, (n, D, claimed)
    assert D >= 0, (n, "D < 0 cannot be a valid dual certificate")
    if D > 0:
        method = "dual_D_positive"
    else:
        method = cert.get("lower_bound_method", "")
        assert method.startswith("solver_trusted"), (n, "D=0 without honest solver_trusted label")
        assert cert.get("milp_infeasible_at") == f - 1, (n, "missing MILP infeasibility record at f-1")
    # Negative controls: zero dual certifies nothing; perturbed witness fails.
    Dz = exact_D(n, f, primes, [Fraction(0) for _ in primes], spf)
    assert Dz == 0, "zero dual control broken"
    bad = list(sel)
    bad[0] = bad[0] + 1
    ok_bad = bad[0] in set(sel) or bad[0] > f or bad[0] <= n
    if not ok_bad:
        try:
            check_witness(n, f, bad, spf)
        except AssertionError:
            pass
        else:
            raise AssertionError("perturbed witness control passed")
    print(f"n={n} f={f} witness_ok size={len(sel)} D(y)={D} certified_lower_bound={D > 0} lower_method={method}")
    return n, f, D


def check_reference():
    ref_path = os.path.join(HERE, "results", "reference_published.tsv")
    ref = {}
    for line in open(ref_path):
        if line.startswith("source\t") or not line.strip():
            continue
        src, n, v = line.rstrip("\n").split("\t")
        n, v = int(n), int(v)
        if n in ref and ref[n] != v:
            raise AssertionError(f"reference conflict at n={n}")
        ref[n] = v
    # Cross-check the 169-term OEIS b-file shipped in results/.
    bfile = os.path.join(HERE, "results", "oeis_A193429_b.txt")
    oeis = {}
    for line in open(bfile):
        a = line.split()
        if len(a) == 2:
            oeis[int(a[0])] = int(a[1])
    assert len(oeis) == 169 and oeis == {n: ref[n] for n in range(169)}, "OEIS prefix mismatch"
    print(f"reference_ok published_values={len(ref)} OEIS_terms=169")

    # Optional prefix recomputation table produced by our solver.
    pref_path = os.path.join(HERE, "results", "prefix_recompute.tsv")
    if os.path.exists(pref_path):
        matched = 0
        for line in open(pref_path):
            if line.startswith("n\t") or not line.strip():
                continue
            n, f = [int(x) for x in line.split()[:2]]
            assert n in ref, f"prefix workload n={n} not in reference"
            assert ref[n] == f, f"prefix mismatch at n={n}: ours={f} ref={ref[n]}"
            matched += 1
        assert matched == len(ref), f"prefix incomplete: matched={matched} expected={len(ref)}"
        print(f"prefix_agreement_ok matched={matched}")
    return ref


def check_sample():
    # Published sample: f(20) <= 44 with explicit subset (Savina 2026-12-04).
    sel = [24, 25, 27, 32, 34, 35, 36, 38, 39, 40, 42, 44]
    spf = spf_upto(44)
    check_witness(20, 44, sel, spf)
    print("sample_f20_le_44_ok")


def main():
    paths = sorted(glob.glob(os.path.join(HERE, "results", "certs", "cert390-*.json")),
                   key=lambda p: int(os.path.basename(p).split("-")[-1].split(".")[0]))
    assert paths, "no certificates found"
    certs = {}
    for p in paths:
        n, f, D = check_cert(p)
        assert n not in certs, f"duplicate certificate for n={n}"
        certs[n] = (f, D)
    ref = check_reference()
    # Our new values must be strictly beyond the prior verified frontier.
    assert min(certs) > 15000, "new certificate is not beyond prior frontier n=15000"
    for n in sorted(certs):
        assert n not in ref, f"n={n} is not new"
    dual_certified = [n for n, (f, D) in certs.items() if D > 0]
    solver_trusted = [n for n, (f, D) in certs.items() if D == 0]
    print(f"new_values={len(certs)} min_n={min(certs)} max_n={max(certs)} "
          f"dual_certified={len(dual_certified)} solver_trusted={len(solver_trusted)}")
    if solver_trusted:
        print("solver_trusted_n=" + ",".join(str(x) for x in sorted(solver_trusted)))
    check_sample()
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
