#!/usr/bin/env python3
"""Independent verifier for the Erdos #695 package of erdos/695.

This script shares no code with code/search_chains.py or code/chain_tools.py.
It checks:
  * every reported chain satisfies p_1=2 and p_{i+1} == 1 mod p_i;
  * every chain prime is proved prime by Pocklington certificates, using
    independent trial-division factorization of the small multipliers;
  * reported improvements against the recorded published frontier;
  * the conditional lower bound for M_23 and its compositeness witnesses;
  * integrity and parsed facts of the saved live snapshots.
"""
import hashlib
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RES = os.path.join(ROOT, "results")


def factor_exact(n):
    """Exact trial-division factorization; leftover >1 after loop is prime."""
    if n <= 0:
        raise ValueError("n must be positive")
    res = {}
    m = n
    d = 2
    while d * d <= m:
        while m % d == 0:
            res[d] = res.get(d, 0) + 1
            m //= d
        d = 3 if d == 2 else d + 2
    if m > 1:
        res[m] = res.get(m, 0) + 1
    return res


def verify_chain(entry, errors):
    h = entry["height"]
    chain = entry["chain"]
    certs = entry["certificates"]
    if len(chain) != h:
        errors.append(f"h={h}: chain length {len(chain)} != {h}")
        return
    if chain[0] != 2:
        errors.append(f"h={h}: chain does not start at 2")
        return
    if len(certs) != h - 1:
        errors.append(f"h={h}: certificate count mismatch")
        return
    if h == 1:
        return
    max_mult = 0
    for i in range(1, h):
        n = chain[i]
        prev = chain[i - 1]
        cert = certs[i - 1]
        if cert.get("index") != i or cert.get("prime") != n or cert.get("predecessor") != prev:
            errors.append(f"h={h}: certificate index/member mismatch at i={i}")
            continue
        if (n - 1) % prev != 0:
            errors.append(f"h={h}: congruence fails at i={i}")
            continue
        m = (n - 1) // prev
        max_mult = max(max_mult, m)
        if cert.get("multiplier") != m:
            errors.append(f"h={h}: multiplier mismatch at i={i}")
        mf = factor_exact(m)
        provided_mf = {int(k): v for k, v in cert.get("multiplier_factors", {}).items()}
        if mf != provided_mf:
            errors.append(f"h={h}: multiplier factorization mismatch at i={i}")
        Q = set(mf)
        Q.add(prev)
        wits = cert.get("witnesses", {})
        if set(wits.keys()) != {str(q) for q in Q}:
            errors.append(f"h={h}: witness prime set mismatch at i={i}")
            continue
        # Pocklington with F=n-1: F > sqrt(n) for n>=3.
        if (n - 1) * (n - 1) <= n:
            errors.append(f"h={h}: Pocklington F>sqrt(n) fails at i={i}")
        for q in sorted(Q):
            a = wits.get(str(q))
            if not isinstance(a, int) or not (1 < a < n):
                errors.append(f"h={h}: invalid witness a for q={q} at i={i}")
                continue
            if pow(a, n - 1, n) != 1:
                errors.append(f"h={h}: Fermat witness fails q={q} at i={i}")
            if math.gcd(pow(a, (n - 1) // q, n) - 1, n) != 1:
                errors.append(f"h={h}: gcd witness fails q={q} at i={i}")
    return max_mult


def main():
    errors = []
    with open(os.path.join(RES, "best_chains.json")) as f:
        best = json.load(f)
    with open(os.path.join(RES, "frontier.json")) as f:
        frontier = json.load(f)
    with open(os.path.join(RES, "lower_bound.json")) as f:
        lb = json.load(f)
    with open(os.path.join(RES, "live_sources.json")) as f:
        live = json.load(f)

    chains = best["chains"]
    if len(chains) != 36:
        errors.append(f"expected 36 chain heights, got {len(chains)}")
    max_mult = 0
    endpoints = []
    for entry in chains:
        mm = verify_chain(entry, errors)
        if mm is not None:
            max_mult = max(max_mult, mm)
        endpoints.append(entry["endpoint"])

    # Strict monotonicity of the best endpoints found.
    for i in range(1, len(endpoints)):
        if not endpoints[i] > endpoints[i - 1]:
            errors.append(f"endpoint not increasing at height {i+1}")

    exact = {int(k): v for k, v in frontier["exact_M_h"].items()}
    pub = {int(k): v for k, v in frontier["published_upper_bounds"].items()}

    improvements = {}
    for entry in chains:
        h = entry["height"]
        end = entry["endpoint"]
        if h in exact and end != exact[h]:
            errors.append(f"exact M_{h} mismatch: {end} != {exact[h]}")
        if h in pub:
            old = pub[h]
            if h in (24, 26, 27, 28):
                if not end < old:
                    errors.append(f"claimed improvement h={h} not strict: {end} vs {old}")
                improvements[str(h)] = {"old": old, "new": end, "factor": old / end}
            elif h in (23, 25):
                if end != old:
                    errors.append(f"unchanged upper h={h} changed: {end} vs {old}")
        if h >= 29:
            if h in pub:
                errors.append(f"unexpected published bound for h={h}")
            improvements[str(h)] = {"old": None, "new": end, "status": "new_upper_bound"}

    # Compare h=29..36 with the greedy A061092 b-file terms.
    greedy = {}
    bfile = os.path.join(RES, "live", "oeis_A061092_b061092_2026-12-25.txt")
    with open(bfile) as f:
        for line in f:
            parts = line.split()
            if len(parts) == 2 and parts[0].isdigit():
                greedy[int(parts[0])] = int(parts[1])
    greedy_improvements = {}
    for h in range(29, 37):
        if h not in greedy:
            errors.append(f"missing greedy A061092 term h={h}")
            continue
        end = endpoints[h - 1]
        if not end < greedy[h]:
            errors.append(f"endpoint h={h} not below greedy A061092 term")
        greedy_improvements[str(h)] = {"new": end, "greedy_A061092_a(h)": greedy[h], "factor": greedy[h] / end}

    # Lower bound check.
    M = lb["M22"]
    if M != exact[22]:
        errors.append("lower_bound M22 differs from frontier exact M22")
    comp = lb["odd_composite_offsets_2_to_84"]
    if len(comp) != 42:
        errors.append(f"lower bound expected 42 offsets, got {len(comp)}")
    for off in range(2, 86, 2):
        rec = comp.get(str(off))
        if rec is None:
            errors.append(f"lower bound missing offset {off}")
            continue
        prod = 1
        for p_s, e in rec["factors"].items():
            prod *= int(p_s) ** e
        if prod != M + off:
            errors.append(f"lower bound factor product wrong at offset {off}")
        if not any(1 < int(p_s) < M + off for p_s in rec["factors"]):
            errors.append(f"lower bound offset {off} has no nontrivial factor")
    f21 = lb["two_M22_plus_1"]
    prod = 1
    for p_s, e in f21["factors"].items():
        prod *= int(p_s) ** e
    if prod != 2 * M + 1:
        errors.append("2*M22+1 factorization product wrong")
    expected_bound = min(4 * M + 1, 2 * (M + 86) + 1)
    if lb["M23_lower_bound"] != expected_bound:
        errors.append(f"lower bound mismatch: {lb['M23_lower_bound']} vs {expected_bound}")

    # Live snapshot hashes and parsed facts.
    for fn, meta in live["files"].items():
        path = os.path.join(ROOT, meta["path"])
        if not os.path.exists(path):
            errors.append(f"missing live snapshot {fn}")
            continue
        h = hashlib.sha256(open(path, "rb").read()).hexdigest()
        if h != meta["sha256"]:
            errors.append(f"snapshot hash mismatch {fn}")
    mm = live["mathmining"]
    rows695 = mm["rows_for_695"]
    if len(rows695) != 3:
        errors.append(f"mathmining expected 3 rows for 695, got {len(rows695)}")
    if not mm["problem_695_not_Noorig"]:
        errors.append("mathmining 695 is unexpectedly NOORIG")
    if mm["has_thealex9817_ruby_for_695"]:
        errors.append("mathmining has unexpected thealex9817 row for 695")
    if live["oeis_A061092"]["b_file_rows"] != 101:
        errors.append("A061092 b-file row count != 101")
    if live["oeis_A082449"]["b_file_rows"] != 23:
        errors.append("A082449 b-file row count != 23")
    if live["oeis_A082449"]["b_file_last"] != [22, 2957807053316399]:
        errors.append("A082449 b-file last term mismatch")
    if not (live["submissions"]["qpz92x"]["checks"].get("VERIFIED") and
            live["submissions"]["rgj598"]["checks"].get("VERIFIED") and
            live["submissions"]["waifuq"]["checks"].get("VERIFIED")):
        errors.append("one or more submission VERIFIED strings missing")

    out = {
        "status": "PASS" if not errors else "FAIL",
        "errors": errors,
        "checked_heights": len(chains),
        "max_chain_height": max(e["height"] for e in chains),
        "max_multiplier_seen": max_mult,
        "certificates_verified": sum(len(e.get("certificates", [])) for e in chains),
        "improvements": improvements,
        "greedy_improvements": greedy_improvements,
        "M23_conditional_lower_bound": lb["M23_lower_bound"],
        "M22_exact": M,
    }
    with open(os.path.join(RES, "independent_verify.json"), "w") as f:
        json.dump(out, f, indent=2, sort_keys=True)
        f.write("\n")

    if errors:
        print("INDEPENDENT VERIFICATION FAIL")
        for e in errors[:50]:
            print(" -", e)
        sys.exit(1)
    print(f"verified chains: {len(chains)} (max height {out['max_chain_height']})")
    print(f"Pocklington certificate steps verified: {out['certificates_verified']}")
    print(f"max multiplier factored: {max_mult}")
    print("improvements over published frontier:")
    for h in sorted(improvements, key=int):
        r = improvements[h]
        if r.get("old") is None:
            print(f"  h={h}: NEW {r['new']}")
        else:
            print(f"  h={h}: {r['old']} -> {r['new']} (x{r['factor']:.4f})")
    print("greedy A061092 improvements h=29..36:")
    for h in sorted(greedy_improvements, key=int):
        r = greedy_improvements[h]
        print(f"  h={h}: new={r['new']} greedy={r['greedy_A061092_a(h)']} (x{r['factor']:.3e})")
    print(f"conditional M23 lower bound: {lb['M23_lower_bound']} (from M22={M})")
    print("live snapshots hashed and facts checked: PASS")
    print("INDEPENDENT VERIFICATION PASS")


if __name__ == "__main__":
    main()
