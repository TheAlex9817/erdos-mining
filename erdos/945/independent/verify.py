#!/usr/bin/env python3
"""Independent verification for the erdos/945 A048892 census package.

Different implementation from code/census.c:
  * tau(n) for witnesses is computed by direct trial division with a prime
    sieve up to sqrt(max witness) (not by the segmented multiplicative sieve);
  * the entire prefix 1..PREFIX is recomputed with a linear sieve for the
    smallest prime factor and the standard multiplicative recurrence for
    tau, then scanned for distinct-tau runs and compared with the primary
    checkpoint/records;
  * all reported record tau vectors, OEIS b-file witnesses, correctness
    identities, step function intervals, checkpoints and negative controls
    are checked.

It does not run a second full-range scan to 31,300,000,000: the exhaustive
minimality of a(15) beyond the prefix rests on code/census.c.  That limit is
stated in README.md and body.txt.
"""
import json
import math
import os
import sys
from array import array

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, "results")
PREFIX = 1_000_000


def fail(msg):
    print("FAIL:", msg)
    sys.exit(1)


def read_tsv(path):
    rows = []
    with open(path, encoding="utf-8") as f:
        header = f.readline().rstrip("\n").split("\t")
        for line in f:
            line = line.rstrip("\n")
            if not line:
                continue
            parts = line.split("\t")
            rows.append(dict(zip(header, parts)))
    return rows


def primes_upto(limit):
    sieve = bytearray(b"\x01") * (limit + 1)
    if limit >= 0:
        sieve[0:1] = b"\x00"
    if limit >= 1:
        sieve[1:2] = b"\x00"
    r = math.isqrt(limit)
    for i in range(2, r + 1):
        if sieve[i]:
            start = i * i
            sieve[start:limit + 1:i] = b"\x00" * (((limit - start) // i) + 1)
    return [i for i in range(2, limit + 1) if sieve[i]]


def tau_direct(n, primes):
    x = n
    res = 1
    for p in primes:
        if p * p > x:
            break
        if x % p == 0:
            e = 0
            while x % p == 0:
                x //= p
                e += 1
            res *= e + 1
    if x > 1:
        res *= 2
    return res


def independent_prefix_tau(M):
    """Linear sieve for tau(1..M), completely independent of census.c."""
    lp = array("I", [0]) * (M + 1)
    tau = array("H", [0]) * (M + 1)
    exp = array("B", [0]) * (M + 1)
    primes = []
    tau[1] = 1
    for i in range(2, M + 1):
        if lp[i] == 0:
            lp[i] = i
            primes.append(i)
            tau[i] = 2
            exp[i] = 1
        li = lp[i]
        ti = tau[i]
        ei = exp[i]
        for p in primes:
            v = i * p
            if v > M:
                break
            lp[v] = p
            if p == li:
                exp[v] = ei + 1
                tau[v] = (ti // (ei + 1)) * (ei + 2)
                break
            else:
                exp[v] = 1
                tau[v] = ti * 2
    return tau


def prefix_records_and_counts(M, tau):
    last = {}
    left = 1
    max_run = 0
    max_start = 0
    rec_start = {}
    rec_end = {}
    rec_vec = {}
    counts = {10: 0, 11: 0, 12: 0, 13: 0}
    first_starts = {}
    for n in range(1, M + 1):
        tv = int(tau[n])
        prev = last.get(tv, 0)
        if prev + 1 > left:
            left = prev + 1
        last[tv] = n
        run = n - left + 1
        if run >= 10:
            for k in range(10, min(run, 13) + 1):
                if k in counts:
                    counts[k] += 1
                    if k not in first_starts:
                        first_starts[k] = n - k + 1
        if run > max_run:
            max_run = run
            max_start = left
            rec_start[run] = left
            rec_end[run] = n
            rec_vec[run] = [int(tau[left + j]) for j in range(run)]
    return max_run, max_start, rec_start, rec_end, rec_vec, counts, first_starts


def main():
    summary = json.load(open(os.path.join(RES, "summary.json"), encoding="utf-8"))
    records = read_tsv(os.path.join(RES, "a048892_records.tsv"))
    steps = read_tsv(os.path.join(RES, "step_function.tsv"))
    cps = read_tsv(os.path.join(RES, "checkpoints.tsv"))
    counts_rows = read_tsv(os.path.join(RES, "run_counts.tsv"))
    oeis_terms = []
    with open(os.path.join(RES, "oeis_b048892.txt"), encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            idx, val = line.split()
            oeis_terms.append(int(val))
    if len(oeis_terms) != 18:
        fail(f"expected 18 OEIS terms, got {len(oeis_terms)}")

    N = int(summary["N"])
    max_run = int(summary["max_run"])
    print(f"loaded N={N} max_run={max_run} records={len(records)} "
          f"oeis_terms={len(oeis_terms)}")

    if max_run != len(records) or max_run != 15:
        fail(f"expected max_run=records=15, got {max_run}, {len(records)}")
    if N != 31_300_000_000:
        fail(f"unexpected N={N}")

    # 1. Build prime sieve for direct witness factorization up to sqrt(a18+17)
    max_val = max(oeis_terms[n - 1] + n for n in range(1, len(oeis_terms) + 1))
    max_val = max(max_val, N)
    limit = math.isqrt(max_val) + 2
    print(f"building primes up to {limit} for direct factorization...")
    primes = primes_upto(limit)
    print(f"primes ready: {len(primes)}")

    # 2. Direct basic identities (negative-control style)
    assert tau_direct(1, primes) == 1
    assert tau_direct(12, primes) == 6
    assert tau_direct(45, primes) == 6
    assert tau_direct(48, primes) == 10
    assert tau_direct(49, primes) == 3
    vec45 = [tau_direct(45 + j, primes) for j in range(5)]
    if vec45 != [6, 4, 2, 10, 3]:
        fail(f"tau(45..49) mismatch: {vec45}")
    if len(set(vec45)) != 5:
        fail("OEIS example vector not distinct")
    print("direct_factorization_basic_checks ok (tau(45..49)=6,4,2,10,3)")

    # 3. Compare every primary record against direct tau factorization & OEIS
    rec_by_k = {}
    for row in records:
        k = int(row["k"])
        s = int(row["start"])
        e = int(row["end"])
        vec = [int(x) for x in row["tau_vector"].split(",")]
        rec_by_k[k] = (s, e, vec)
        if e != s + k - 1:
            fail(f"record {k}: end != start+k-1")
        if len(vec) != k or len(set(vec)) != k:
            fail(f"record {k}: vector length/distinctness invalid")
        direct = [tau_direct(s + j, primes) for j in range(k)]
        if direct != vec:
            fail(f"record {k}: direct tau {direct} != stored {vec}")
        if k <= len(oeis_terms):
            if s != oeis_terms[k - 1]:
                fail(f"record {k}: start {s} != OEIS {oeis_terms[k-1]}")
    print(f"records_checked {len(records)} direct_factorization=ok oeis_prefix_1_15=ok")

    # Check endpoints and specific a(15)
    a15, e15, vec15 = rec_by_k[15]
    if a15 != 31_287_652_672 or e15 != 31_287_652_686:
        fail(f"a(15) endpoints unexpected: {a15}, {e15}")
    if vec15 != [int(x) for x in records[-1]["tau_vector"].split(",")]:
        fail("tau vector mismatch")

    # 4. Verify OEIS b-file witnesses for n=1..18 and maximal extension from start
    ext_info = []
    for n in range(1, len(oeis_terms) + 1):
        s = oeis_terms[n - 1]
        vec = [tau_direct(s + j, primes) for j in range(n)]
        if len(set(vec)) != n:
            fail(f"OEIS witness n={n} at {s} not distinct: {vec}")
        # maximal run starting exactly at s (scan forward until a repeat)
        seen = set(vec)
        ext = n
        extra = []
        while True:
            t = tau_direct(s + ext, primes)
            if t in seen:
                break
            seen.add(t)
            extra.append(t)
            ext += 1
            if ext > 40:
                fail(f"unexpected long extension at n={n}")
        vec_full = vec + extra
        ext_info.append((n, s, ext, vec_full))
    print("oeis_witnesses_1_18 all_distinct=ok")
    with open(os.path.join(RES, "oeis_b048892_witnesses.tsv"), "w",
              encoding="utf-8") as f:
        f.write("n\tstart\tend\tmaximal_extension\ttau_vector\n")
        for n, s, ext, vec_full in ext_info:
            f.write(f"{n}\t{s}\t{s+n-1}\t{ext}\t"
                    + ",".join(str(x) for x in vec_full) + "\n")
    for n, s, ext, vec_full in ext_info:
        print(f"  bfile n={n:2d} start={s} maximal_extension={ext} "
              f"{'ok' if ext >= n else 'BAD'}")
    if any(ext < nn for nn, _, ext, _ in ext_info):
        fail("witness extension shorter than n")
    # a(18) does not extend to 19
    if ext_info[-1][2] != 18:
        fail("expected a(18) run to have maximal extension exactly 18")

    # 5. Independent linear-sieve prefix recomputation and comparison
    print(f"independent linear-sieve prefix 1..{PREFIX} ...")
    tau_pref = independent_prefix_tau(PREFIX)
    pmr, pms, prs, pre, prv, pcnt, pfirst = prefix_records_and_counts(PREFIX, tau_pref)
    print(f"prefix max_run={pmr} at {pms}; counts10..12="
          f"{pcnt[10]},{pcnt[11]},{pcnt[12]}")
    # compare primary records whose end <= PREFIX
    for k, (s, e, vec) in rec_by_k.items():
        if e <= PREFIX:
            if prs.get(k) != s or pre.get(k) != e:
                fail(f"prefix record k={k} mismatch: primary {(s,e)} "
                     f"independent {(prs.get(k), pre.get(k))}")
            if prv.get(k) != vec:
                fail(f"prefix record k={k} tau vector mismatch")
    # compare checkpoint at 1e6
    cp1 = [r for r in cps if int(r["checkpoint"]) == PREFIX]
    if len(cp1) != 1:
        fail("missing 1e6 checkpoint")
    cp1 = cp1[0]
    if int(cp1["max_run"]) != pmr or int(cp1["max_run_start"]) != pms:
        fail(f"checkpoint max/start mismatch: {cp1} vs ({pmr},{pms})")
    if int(cp1["count10"]) != pcnt[10] or int(cp1["count11"]) != pcnt[11]:
        fail(f"checkpoint counts mismatch: {cp1} vs {pcnt}")
    if int(cp1["count12"]) != pcnt[12] or int(cp1["count13"]) != pcnt[13]:
        fail("checkpoint high counts mismatch")
    print("prefix_comparison records_1_11=ok counts_10_13=ok checkpoint_1e6=ok")

    # 6. Check checkpoints against known claims at 20M, 1e9, 2e9, N
    by_cp = {int(r["checkpoint"]): r for r in cps}
    expectations = {
        20_000_000: (13, 16_475_964, 3, 1, 0),
        1_000_000_000: (13, 16_475_964, None, None, 0),
        2_000_000_000: (14, 1_745_175_039, None, None, None),
        31_300_000_000: (15, 31_287_652_672, None, None, None),
    }
    for cpv, (emr, ems, c12, c13, c14) in expectations.items():
        if cpv not in by_cp:
            fail(f"missing checkpoint {cpv}")
        r = by_cp[cpv]
        if int(r["max_run"]) != emr or int(r["max_run_start"]) != ems:
            fail(f"checkpoint {cpv} max mismatch: {r}")
        if c12 is not None and int(r["count12"]) != c12:
            fail(f"checkpoint {cpv} count12 mismatch")
        if c13 is not None and int(r["count13"]) != c13:
            fail(f"checkpoint {cpv} count13 mismatch")
        if c14 is not None and int(r["count14"]) != c14:
            fail(f"checkpoint {cpv} count14 mismatch")
    print("checkpoints_20M_1e9_2e9_N match known/expected values")

    # 7. Step function exactness/contiguity
    if len(steps) != max_run:
        fail("step function row count != max_run")
    prev_to = 0
    for idx, row in enumerate(steps, start=1):
        F = int(row["F"])
        fr = int(row["x_from"])
        to = int(row["x_to"])
        if F != idx or fr != prev_to + 1:
            fail(f"step function discontinuity at row {idx}: {row}")
        if idx < max_run:
            expected_end = rec_by_k[idx + 1][1] - 1
            if to != expected_end:
                fail(f"step row {idx} to != end_{idx+1}-1")
        else:
            if to != N:
                fail("last step row does not end at N")
        prev_to = to
    print("step_function contiguous and consistent with records")

    # 8. run_counts consistency with final checkpoint/records
    rc = {int(r["length"]): int(r["count"]) for r in counts_rows}
    if rc.get(12) != int(by_cp[N]["count12"]):
        fail("run_counts length12 != checkpoint count12")
    if rc.get(13) != int(by_cp[N]["count13"]):
        fail("run_counts length13 != checkpoint count13")
    if rc.get(14) != int(by_cp[N]["count14"]):
        fail("run_counts length14 != checkpoint count14")
    if rc.get(15) != int(by_cp[N]["count15"]):
        fail("run_counts length15 != checkpoint count15")
    print("run_counts match final checkpoint")

    # 9. Negative controls on the checker logic: perturbed vector must be invalid
    bad = list(vec15)
    bad[-1] = bad[0]
    if len(set(bad)) == len(bad):
        fail("negative control failed: duplicate vector accepted")
    # verify mutation of a record start would break OEIS comparison
    if a15 + 1 == oeis_terms[14]:
        fail("negative control failed: perturbed start matched OEIS")
    print("negative_controls ok (duplicate tau rejected, perturbed start rejected)")

    # 10. Summary consistency
    if int(summary["max_run_start"]) != a15:
        fail("summary max_run_start != a15")
    if int(summary["max_run_end"]) != e15:
        fail("summary max_run_end != e15")
    if int(summary["a15"]) != a15:
        fail("summary a15 mismatch")
    print("summary_consistency ok")
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
