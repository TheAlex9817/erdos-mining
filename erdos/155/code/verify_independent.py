#!/usr/bin/env python3
"""Independent pure-Python verification for the Erdos #155 Delta=9 package.

No code is shared with code/solve_pair.c.  The script:
  1. Recomputes the definitions of L2_pair / L2_ord from scratch for Delta=2..5.
  2. Audits the published Shearer scope-94 (2,8)-DTS examples.
  3. Audits the new ordered 9-element witness of length K=95.
  4. Checks the arithmetic consequences recorded in results/thresholds.json.
  5. Runs negative controls to make sure the audit predicates reject corruption.

Exit code 0 means ALL VERIFICATION CHECKS PASSED.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def positive_diffs(A):
    n = len(A)
    return [A[j] - A[i] for i in range(n) for j in range(i + 1, n)]

def diff_set(A):
    return set(positive_diffs(A))

def is_increasing_distinct(A):
    return all(A[i] < A[i + 1] for i in range(len(A) - 1))

def is_sidon(A):
    ds = positive_diffs(A)
    return len(ds) == len(set(ds))

def is_ordered_pair(B, C):
    if len(B) != len(C) or not is_increasing_distinct(B) or not is_increasing_distinct(C):
        return False
    if not is_sidon(B) or not is_sidon(C):
        return False
    if diff_set(B) & diff_set(C):
        return False
    return all(b <= c for b, c in zip(B, C))

def is_pair(B, C):
    return (len(B) == len(C) and is_increasing_distinct(B) and is_increasing_distinct(C)
            and is_sidon(B) and is_sidon(C) and not (diff_set(B) & diff_set(C)))

# ---------- small exact recomputation of L2_pair / L2_ord for Delta=2..5 ----------
OGR = [0, 0, 1, 3, 6, 11, 17, 25, 34, 44, 55, 72, 85, 106]

def generate_normalized(D, M):
    cur = [0] * D
    out = []
    def dfs(depth, used):
        if depth == D:
            out.append(tuple(cur))
            return
        rem_after = D - depth - 1
        hi = M - rem_after * (rem_after + 1) // 2
        for v in range(cur[depth - 1] + 1, hi + 1):
            newbits = 0
            ok = True
            for j in range(depth):
                bit = 1 << (v - cur[j])
                if used & bit:
                    ok = False
                    break
                newbits |= bit
            if ok:
                cur[depth] = v
                dfs(depth + 1, used | newbits)
    dfs(1, 0)
    return out

def exact_pair_sat(D, M):
    sets = generate_normalized(D, M)
    masks = [sum(1 << d for d in diff_set(A)) for A in sets]
    n = len(sets)
    for i in range(n):
        mi = masks[i]
        for j in range(i, n):
            if not (mi & masks[j]):
                return (sets[i], sets[j])
    return None

def exact_ordered_sat(D, M):
    sets = generate_normalized(D, M)
    masks = [sum(1 << d for d in diff_set(A)) for A in sets]
    for i, A in enumerate(sets):
        mi = masks[i]
        for j, B in enumerate(sets):
            if mi & masks[j]:
                continue
            t = max(0, max(A[k] - B[k] for k in range(D)))
            if B[-1] + t <= M:
                return (A, tuple(x + t for x in B))
    return None

def check_small_definitions():
    expected_pair = {2: 3, 3: 8, 4: 14, 5: 23}
    expected_ord = {2: 3, 3: 8, 4: 14, 5: 24}
    for D in (2, 3, 4, 5):
        # Find minimal K (max element M = K-1) by testing M upward.
        Mpair = None
        for M in range(D * (D - 1), 40):
            w = exact_pair_sat(D, M)
            if w:
                Mpair = M
                break
        assert Mpair is not None and Mpair + 1 == expected_pair[D], (D, Mpair)
        Mord = None
        for M in range(D * (D - 1), 40):
            w = exact_ordered_sat(D, M)
            if w:
                Mord = M
                break
        assert Mord is not None and Mord + 1 == expected_ord[D], (D, Mord)
        print(f"PASS small exact: Delta={D} L2_pair={Mpair+1} L2_ord={Mord+1}")
    # Sanity of OEIS A010895 mapping for n=Delta-1 (n=1..4 -> 2,7,13,22)
    assert [expected_pair[D] - 1 for D in (2, 3, 4, 5)] == [2, 7, 13, 22]
    print("PASS OEIS A010895 small terms match L2_pair(Delta)-1")

def check_shear_examples():
    examples = [
        ([0, 10, 15, 29, 45, 51, 77, 85, 94], [0, 1, 3, 24, 28, 61, 74, 81, 92]),
        ([0, 14, 16, 22, 34, 43, 62, 79, 94], [0, 4, 7, 37, 42, 68, 81, 91, 92]),
    ]
    for idx, (X, Y) in enumerate(examples, 1):
        assert len(X) == len(Y) == 9
        assert is_pair(X, Y), f"Shearer example {idx} fails pair audit"
        assert max(max(X), max(Y)) == 94
        print(f"PASS Shearer scope-94 example {idx}: 72 distinct differences, max mark 94")
    # Derive our ordered witness from example 1:
    X, Y = examples[0]
    Yref = sorted(max(Y) - y for y in Y)       # reflection about 92
    C = tuple(y + 2 for y in Yref)              # shift right by 2
    B = tuple(X)
    assert is_ordered_pair(B, C)
    assert max(max(B), max(C)) == 94
    assert B == (0, 10, 15, 29, 45, 51, 77, 85, 94)
    assert C == (2, 13, 20, 33, 66, 70, 91, 93, 94)
    print("PASS ordered Delta=9 witness at K=95 (values 0..94), b_i <= c_i")
    print("PASS witness difference counts: |DB|=36 |DC|=36 |DB union DC|=72")
    # Minimal ordered shift check: t_min from C normalized
    Cnorm = tuple(c - C[0] for c in C)
    tmin = max(max(0, max(B[i] - Cnorm[i] for i in range(9))), 0)
    assert tmin == 2 and max(C) == 94
    print("PASS ordered witness realizes K=95 = 1+max(max(B), max(C)); t_min=2")

def check_json_consistency():
    path = os.path.join(ROOT, "results", "thresholds.json")
    with open(path) as f:
        data = json.load(f)
    byd = {row["delta"]: row for row in data["thresholds"]}
    for D, lp, lo in [(2, 3, 3), (3, 8, 8), (4, 14, 14), (5, 23, 24),
                      (6, 35, 37), (7, 52, 53), (8, 71, 73), (9, 95, 95)]:
        assert byd[D]["L2_pair"] == lp
        assert byd[D]["L2_ord"] == lo
    w = data["delta9"]["ordered_witness"]
    B, C = tuple(w["B"]), tuple(w["C"])
    assert is_ordered_pair(B, C)
    assert max(max(B), max(C)) == 94
    assert "1 <= k <= 94" in data["delta9"]["increment_consequence"]
    print("PASS results/thresholds.json constants and witness consistent")

def check_negative_controls():
    B = [0, 10, 15, 29, 45, 51, 77, 85, 94]
    C = [2, 13, 20, 33, 66, 70, 91, 93, 94]
    # 1. Order violation: shift first element of C below B[0]
    Cbad = [0, 13, 20, 33, 66, 70, 91, 93, 94]
    assert not is_ordered_pair(B, Cbad), "order control failed"
    # 2. Non-Sidon set (equal spacing)
    assert not is_sidon([0, 1, 2, 3]), "Sidon control failed"
    # 3. Shared difference across sets
    assert not is_pair([0, 1, 4], [0, 1, 4]), "disjointness control failed"
    # 4. Difference collision inside one set
    assert not is_sidon([0, 2, 4]), "difference-collision control failed"
    print("PASS negative controls (4 planted faults rejected)")

def main():
    print("Independent verification script (pure Python, stdlib only)")
    print("Working root:", ROOT)
    check_small_definitions()
    check_shear_examples()
    check_json_consistency()
    check_negative_controls()
    print("ALL VERIFICATION CHECKS PASSED")
    return 0

if __name__ == "__main__":
    sys.exit(main())
