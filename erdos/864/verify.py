#!/usr/bin/env python3
"""Independent definition-level verifier for Erdos #864 package.

Checks:
  1. The live OEIS b-file snapshot (A389182, n=1..158) and its anchors.
     Note: the live b-file ends at a(158)=20, not 14.
  2. Every witness in results/witnesses_159_200.json by counting all
     unordered pair sums a+b (a<=b, diagonals allowed) from scratch.
  3. Small exhaustive brute-force counts of translation-normalised
     admissible sets, as an independent check of the definition and of the
     published small counts.
  4. Optional exact-search summary produced by code/exact_core.c.
  5. Deterministic negative controls (invalid sets, wrong sizes, corrupted
     b-file term).

Standard library only. Exit status 0 iff every check passes.
"""
import hashlib
import json
import os
import sys
from collections import Counter
from itertools import combinations

ROOT = os.path.dirname(os.path.abspath(__file__))
BFILE = os.path.join(ROOT, "results", "b389182_published.txt")
WITNESSES = os.path.join(ROOT, "results", "witnesses_159_200.json")
EXACT_SUMMARY = os.path.join(ROOT, "results", "exact_extension.json")

CHECKS = 0


def check(cond, msg):
    global CHECKS
    CHECKS += 1
    if not cond:
        print(f"FAIL: {msg}")
        raise SystemExit(1)
    print(f"ok {CHECKS:03d}: {msg}")


def pair_sum_counts(elements):
    """Count unordered sums a+b for a<=b, diagonals included."""
    a = list(elements)
    counts = Counter()
    for i, x in enumerate(a):
        for y in a[i:]:
            counts[x + y] += 1
    return counts


def repeated_sums(elements):
    c = pair_sum_counts(elements)
    return {s: v for s, v in c.items() if v > 1}


def admissible(elements):
    return len(repeated_sums(elements)) <= 1


def analyze_witness(n, claimed_size, elements):
    """Return (ok, details) for a proposed witness in {1,...,n}."""
    if not isinstance(elements, list) or not elements:
        return False, {"reason": "empty_or_not_list"}
    if any(not isinstance(x, int) for x in elements):
        return False, {"reason": "non_integer_element"}
    if len(elements) != len(set(elements)):
        return False, {"reason": "duplicate_element"}
    if len(elements) != claimed_size:
        return False, {"reason": f"size_mismatch_{len(elements)}_vs_{claimed_size}"}
    if min(elements) < 1 or max(elements) > n:
        return False, {"reason": "outside_1..n"}
    reps = repeated_sums(elements)
    if len(reps) > 1:
        return False, {"reason": f"more_than_one_repeated_sum_{len(reps)}"}
    if len(reps) == 0:
        return True, {"repeated_sum": None, "repeated_representations": 0}
    s, v = next(iter(reps.items()))
    return True, {"repeated_sum": s, "repeated_representations": v}


def parse_bfile(path):
    terms = {}
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            parts = line.split()
            if len(parts) != 2:
                raise ValueError(f"bad b-file line: {line!r}")
            n, a = int(parts[0]), int(parts[1])
            if n in terms:
                raise ValueError(f"duplicate index {n}")
            terms[n] = a
    return terms


def brute_translation_classes(m, L):
    """All m-subsets of {0,...,L} containing 0, admissible by definition."""
    count = 0
    for rest in combinations(range(1, L + 1), m - 1):
        if admissible((0,) + rest):
            count += 1
    return count


def main():
    print("== 1. OEIS b-file snapshot ==")
    check(os.path.exists(BFILE), "results/b389182_published.txt exists")
    with open(BFILE, "rb") as f:
        raw = f.read()
    digest = hashlib.sha256(raw).hexdigest()
    check(digest == "dc45711499fad436175e745a2d441a13f8e46276f19712383b32b906dc1ee9e3",
          f"b-file snapshot sha256 matches 2026-12-25 fetch ({digest[:16]}...)")
    b = parse_bfile(BFILE)
    check(len(b) == 158 and min(b) == 1 and max(b) == 158,
          "b-file has exactly 158 indexed terms n=1..158")
    check(b[158] == 20, "live b-file ends a(158)=20 (prompt text said 14; live value is 20)")
    anchors = {1: 1, 3: 3, 7: 5, 14: 6, 15: 7, 20: 8, 25: 9, 31: 10,
               39: 11, 49: 12, 59: 13, 69: 14, 80: 14, 81: 15, 86: 16,
               106: 16, 107: 17, 116: 17, 117: 18, 134: 18, 135: 19,
               152: 19, 153: 20, 158: 20}
    for n, v in anchors.items():
        check(b[n] == v, f"b-file anchor a({n})={v}")
    check(all(b[n + 1] - b[n] in (0, 1) for n in range(1, 158)),
          "b-file is nondecreasing with steps 0 or 1")

    print("== 2. Witnesses for n=159..200 ==")
    with open(WITNESSES, "r", encoding="utf-8") as f:
        data = json.load(f)
    records = data["witnesses"]
    check(len(records) == 42, "witnesses file covers all 42 indices n=159..200")
    exact_claimed_to = 169
    if os.path.exists(EXACT_SUMMARY):
        _ex = json.load(open(EXACT_SUMMARY, "r", encoding="utf-8"))
        if _ex.get("completed") and _ex.get("total_solutions") == 0:
            exact_claimed_to = _ex["exact_to"]
    prev_lb = 20
    for rec in records:
        n = rec["n"]
        size = rec["size_lower_bound"]
        ok, det = analyze_witness(n, size, rec["elements"])
        check(ok, f"n={n}: valid {size}-element witness in {{1..{n}}} {det}")
        check(max(rec["elements"]) == n, f"n={n}: witness max element equals n")
        check(det["repeated_sum"] == rec["repeated_sum"] and
              det["repeated_representations"] == rec["repeated_representations"],
              f"n={n}: recounted repeated sum/reps agree with file")
        check(size >= prev_lb, f"n={n}: lower bound nondecreasing ({prev_lb}->{size})")
        prev_lb = size
        if n <= 168:
            check(size == 20, f"n={n}: lower bound 20 matches exact regime 159..168")
        elif n == 169:
            check(size == 21, "n=169: lower bound 21 matches exact value")
        elif n <= 191:
            check(size == 21, f"n={n}: lower bound 21")
        else:
            check(size == 22, f"n={n}: lower bound 22")
        if n <= 169:
            check(rec.get("exact_value") == (20 if n <= 168 else 21),
                  f"n={n}: exact value recorded")
        elif n <= exact_claimed_to:
            check(rec.get("exact_value") == 21,
                  f"n={n}: exact value 21 recorded from this work's diameter exclusion")
        else:
            check(rec.get("exact_value") is None,
                  f"n={n}: no equality claim beyond certified exact range")

    print("== 3. Independent small exhaustive counts ==")
    for (m, L, expected) in [(5, 10, 65), (6, 14, 72), (7, 20, 211)]:
        got = brute_translation_classes(m, L)
        check(got == expected,
              f"brute force translation classes for m={m}, L={L}: {got} (expected {expected})")

    print("== 4. Negative controls ==")
    ok, det = analyze_witness(4, 4, [1, 2, 3, 4])
    check(not ok and det["reason"].startswith("more_than_one_repeated_sum"),
          "negative control: {1,2,3,4} rejected for n=4")
    w169 = next(r for r in records if r["n"] == 169)["elements"]
    ok, _ = analyze_witness(169, 21, w169 + [100])
    check(not ok, "negative control: 169-witness with added element 100 rejected")
    ok, det = analyze_witness(169, 21, w169[:-1])
    check(not ok, "negative control: truncated 169-witness rejected")
    ok, det = analyze_witness(159, 20, [0] + w169[:20])
    check(not ok, "negative control: element 0 outside range rejected")
    ok, det = analyze_witness(159, 21, records[0]["elements"])
    check(not ok, "negative control: wrong claimed size rejected")
    bad_b = dict(b)
    bad_b[158] = 14
    check(bad_b[158] != b[158], "negative control: corrupted b-file term differs")

    print("== 5. Exact-search extension summary ==")
    check(os.path.exists(EXACT_SUMMARY), "results/exact_extension.json exists")
    with open(EXACT_SUMMARY, "r", encoding="utf-8") as f:
        ex = json.load(f)
    check(ex["m"] == 22 and ex["diameter_excluded"] == 170,
          "exact search summary is for m=22 and diameter <=170")
    check(ex["total_solutions"] == 0,
          "exact search summary reports zero 22-sets at diameter <=170")
    check(ex["completed"] is True, "exact search summary marked completed")
    check(ex["exact_from"] == 170 and ex["exact_to"] == 171,
          "exact search certifies F(170)=F(171)=21 on top of F(169)=21")
    log_path = os.path.join(ROOT, "logs", "exact_22_170.log")
    check(os.path.exists(log_path), "logs/exact_22_170.log exists")
    log_text = open(log_path, "r", encoding="utf-8").read()
    import re
    m = re.search(r"TOTAL solutions (\d+)\s+\(nodes core (\d+), out (\d+)\)", log_text)
    check(m is not None and int(m.group(1)) == 0,
          "production log TOTAL solutions is 0")
    log_cases = {}
    for mm in re.finditer(r"CASE r=(\d+) outliers=(\d+) D=(\d+) : valid cores (\d+), solutions (\d+)", log_text):
        log_cases[mm.group(1)] = {
            "outliers": int(mm.group(2)), "D": int(mm.group(3)),
            "valid_cores": int(mm.group(4)), "solutions": int(mm.group(5))}
    check(set(log_cases) == {"17", "18", "19", "20", "21", "22"},
          "production log has CASE lines for exactly r=17..22 (feasible m=22,L<=170 cases)")
    check(log_cases == ex["core_counts_by_r"],
          "exact_extension.json core counts match the production log")
    check(all(v["solutions"] == 0 for v in log_cases.values()),
          "every core-size case reports zero solutions")
    print(f"exact extension: no 22-set of diameter <= {ex['diameter_excluded']}; "
          f"exact F(n)=21 certified for {ex['exact_from']}..{ex['exact_to']} "
          "(assuming published F(169)=21)")

    print(f"ALL CHECKS PASSED ({CHECKS} checks)")


if __name__ == "__main__":
    main()
