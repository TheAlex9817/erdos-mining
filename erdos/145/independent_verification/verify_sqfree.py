#!/usr/bin/env python3
"""Independent verification for erdos/145 finite squarefree gap moments.

Two independent checks are performed:

1. OEIS control.  The bundled OEIS b-files for A005117 (first 60794
   squarefree numbers, through 99998) and A076259 (first 10000 gaps) are
   checked, and the exact distribution at X=10000 is reconstructed from
   A005117 and compared with the C result.
2. Independent algorithm up to X=10^7.  Möbius values mu(n) are computed
   with an Euler linear sieve (least-prime-factor recurrence), and n is
   squarefree iff mu(n) != 0.  This differs from the C program, which
   segments the interval and marks multiples of p^2 for every prime p.
   The full exact moments and gap histograms at X=10000, 10^5, 10^6 and
   10^7 are compared with the C output.

All comparisons are exact integer comparisons except the printed decimal
columns, which are checked to 1e-12.
"""

from array import array
from bisect import bisect_right
from pathlib import Path
import csv
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA = HERE / "data"
RESULTS = ROOT / "results"

CHECK_CUTOFFS = [10_000, 100_000, 1_000_000, 10_000_000]
TOL = 1e-12


def fail(msg):
    raise AssertionError(msg)


def read_bfile(path):
    vals = []
    for line in path.read_text(encoding="ascii").splitlines():
        line = line.strip()
        if not line:
            continue
        parts = line.split()
        if len(parts) != 2:
            fail(f"bad b-file line in {path}: {line!r}")
        idx, val = int(parts[0]), int(parts[1])
        if idx != len(vals) + 1:
            fail(f"non-sequential b-file index in {path}: {idx} vs {len(vals)+1}")
        vals.append(val)
    return vals


def small_primes(n):
    sieve = bytearray(b"\x01") * (n + 1)
    sieve[0:2] = b"\x00\x00"
    for p in range(2, int(n ** 0.5) + 1):
        if sieve[p]:
            sieve[p * p :: p] = b"\x00" * (((n - p * p) // p) + 1)
    return [i for i in range(2, n + 1) if sieve[i]]


def is_squarefree_trial(n, primes):
    for p in primes:
        q = p * p
        if q > n:
            break
        if n % q == 0:
            return False
    return True


def summarize_from_values(values, X):
    """Summarize gaps with left endpoint s_n <= X from a sorted squarefree list.

    values must extend past X so the crossing gap can be included.
    """
    idx = bisect_right(values, X)
    if idx == 0 or idx >= len(values):
        fail(f"squarefree list does not bracket X={X}")
    hist = {}
    N = idx
    total = 0
    total_sq = 0
    max_gap = 0
    for i in range(idx):
        g = values[i + 1] - values[i]
        hist[g] = hist.get(g, 0) + 1
        total += g
        total_sq += g * g
        if g > max_gap:
            max_gap = g
    return {
        "N": N,
        "sum_gaps": total,
        "sum_gaps_sq": total_sq,
        "next_sf": values[idx],
        "max_gap": max_gap,
        "hist": hist,
    }


def linear_mobius_snapshots(limit, cutoffs):
    """Compute mu(1..limit) with an Euler linear sieve and summarize cutoffs."""
    t0 = time.time()
    mu = array("b", [0]) * (limit + 1)
    composite = bytearray(limit + 1)
    primes = array("I")
    mu[1] = 1
    for i in range(2, limit + 1):
        if not composite[i]:
            primes.append(i)
            mu[i] = -1
        for p in primes:
            v = i * p
            if v > limit:
                break
            composite[v] = 1
            if i % p == 0:
                mu[v] = 0
                break
            mu[v] = -mu[i]
    t_sieve = time.time() - t0
    print(f"linear Möbius sieve: limit={limit}, primes={len(primes)}, time={t_sieve:.2f}s")

    t1 = time.time()
    pending = sorted(cutoffs)
    out = {}
    hist = {}
    prev = 1  # s_1 = 1 is squarefree; mu[1] = 1
    N = total = total_sq = max_gap = 0
    for i in range(2, limit + 1):
        if mu[i] == 0:
            continue
        g = i - prev
        prev = i
        N += 1
        total += g
        total_sq += g * g
        hist[g] = hist.get(g, 0) + 1
        if g > max_gap:
            max_gap = g
        while pending and pending[0] < i:
            X = pending.pop(0)
            out[X] = {
                "N": N,
                "sum_gaps": total,
                "sum_gaps_sq": total_sq,
                "next_sf": i,
                "max_gap": max_gap,
                "hist": dict(hist),
            }
        if not pending:
            break
    if pending:
        fail(f"look-ahead limit too small; pending cutoffs: {pending}")
    t_scan = time.time() - t1
    print(f"linear scan: time={t_scan:.2f}s")
    return out


def load_c_moments():
    by_x = {}
    with (RESULTS / "moments.csv").open(newline="", encoding="ascii") as f:
        for row in csv.DictReader(f):
            X = int(row["X"])
            by_x[X] = row
    return by_x


def load_c_hist(X):
    hist = {}
    with (RESULTS / f"gap_distribution_{X}.csv").open(newline="", encoding="ascii") as f:
        for row in csv.DictReader(f):
            hist[int(row["gap"])] = (int(row["count"]), float(row["fraction_of_gaps"]))
    return hist


def check_result(label, ref, c_row, c_hist):
    X = ref.get("X")
    if X is None:
        X = int(c_row["X"])
    N = ref["N"]
    if int(c_row["N_squarefree_le_X"]) != N or int(c_row["gaps_counted"]) != N:
        fail(f"{label}: squarefree/gap count mismatch")
    if int(c_row["sum_gaps"]) != ref["sum_gaps"]:
        fail(f"{label}: sum_gaps mismatch")
    if int(c_row["sum_gaps_squared"]) != ref["sum_gaps_sq"]:
        fail(f"{label}: sum_gaps_squared mismatch")
    if int(c_row["first_squarefree_gt_X"]) != ref["next_sf"]:
        fail(f"{label}: first squarefree after X mismatch")
    if int(c_row["max_gap"]) != ref["max_gap"]:
        fail(f"{label}: max gap mismatch")
    if ref["sum_gaps"] != ref["next_sf"] - 1:
        fail(f"{label}: telescoping identity fails")
    if abs(float(c_row["L2_over_X"]) - ref["sum_gaps_sq"] / X) > TOL:
        fail(f"{label}: L2_over_X decimal mismatch")
    if abs(float(c_row["mean_gap"]) - ref["sum_gaps"] / N) > TOL:
        fail(f"{label}: mean_gap decimal mismatch")
    if abs(float(c_row["mean_square_gap"]) - ref["sum_gaps_sq"] / N) > TOL:
        fail(f"{label}: mean_square_gap decimal mismatch")

    expected_h = ref["hist"]
    if set(c_hist) != set(range(1, ref["max_gap"] + 1)):
        fail(f"{label}: gap support mismatch")
    if sum(cnt for cnt, _ in c_hist.values()) != N:
        fail(f"{label}: histogram counts do not sum to N")
    for g, cnt in expected_h.items():
        if c_hist[g][0] != cnt:
            fail(f"{label}: count mismatch at gap {g}: {c_hist[g][0]} vs {cnt}")
        if abs(c_hist[g][1] - cnt / N) > TOL:
            fail(f"{label}: fraction mismatch at gap {g}")
    for g in range(1, ref["max_gap"] + 1):
        if g not in expected_h and c_hist[g][0] != 0:
            fail(f"{label}: nonzero count for absent gap {g}")
    print(
        f"PASS {label}: X={X} N={N} sum_sq={ref['sum_gaps_sq']} "
        f"L2={ref['sum_gaps_sq']/X:.12f} max_gap={ref['max_gap']}"
    )


def main():
    print("=== independent verification: erdos/145 ===")
    print(f"results dir: {RESULTS}")

    # --- 1. OEIS external control -----------------------------------------
    b117 = read_bfile(DATA / "b005117.txt")
    b259 = read_bfile(DATA / "b076259.txt")
    if len(b117) != 60794 or len(b259) != 10000:
        fail("unexpected OEIS b-file lengths")
    if any(b117[i] >= b117[i + 1] for i in range(len(b117) - 1)):
        fail("A005117 b-file is not strictly increasing")

    primes_small = small_primes(320)
    # Validate every A005117 entry independently by trial division.
    for v in b117:
        if not is_squarefree_trial(v, primes_small):
            fail(f"A005117 entry is not squarefree: {v}")
    # Check completeness through 10000.
    brute_10k = [n for n in range(1, 10001) if is_squarefree_trial(n, primes_small)]
    if [v for v in b117 if v <= 10000] != brute_10k:
        fail("A005117 b-file incomplete or wrong through 10000")
    # Check all first 10000 A076259 gaps against differences of A005117.
    gaps_from_117 = [b117[i + 1] - b117[i] for i in range(10000)]
    if gaps_from_117 != b259:
        fail("A076259 first 10000 terms disagree with A005117 differences")
    print(
        f"PASS OEIS control: A005117 {len(b117)} terms through {b117[-1]} "
        f"all squarefree; A076259 first {len(b259)} gaps match; complete through 10000"
    )

    c_moments = load_c_moments()

    # Structural consistency of every reported X, including X > 10^7
    # (which are not independently recomputed here).
    for X, row in sorted(c_moments.items()):
        hist = load_c_hist(X)
        N = int(row["N_squarefree_le_X"])
        total = sum(cnt for cnt, _ in hist.values())
        if total != N or int(row["gaps_counted"]) != N:
            fail(f"consistency X={X}: histogram count {total} != N {N}")
        s1 = sum(g * cnt for g, (cnt, _) in hist.items())
        s2 = sum(g * g * cnt for g, (cnt, _) in hist.items())
        if s1 != int(row["sum_gaps"]) or s2 != int(row["sum_gaps_squared"]):
            fail(f"consistency X={X}: histogram moments disagree")
        if max(g for g, (cnt, _) in hist.items() if cnt) != int(row["max_gap"]):
            fail(f"consistency X={X}: max gap disagrees")
        if s1 != int(row["first_squarefree_gt_X"]) - 1:
            fail(f"consistency X={X}: telescoping identity fails")
        for g, (cnt, frac) in hist.items():
            if abs(frac - cnt / N) > TOL:
                fail(f"consistency X={X}: fraction wrong at gap {g}")
            if frac < 0:
                fail(f"consistency X={X}: negative fraction at gap {g}")
    print(
        f"PASS structural consistency for all {len(c_moments)} reported X values "
        f"(up to {max(c_moments)})"
    )

    ref_10k = summarize_from_values(b117, 10000)
    ref_10k["X"] = 10000
    check_result("OEIS X=10000", ref_10k, c_moments[10000], load_c_hist(10000))

    # --- 2. Independent Euler-linear-sieve computation up to 10^7 ---------
    limit = max(CHECK_CUTOFFS) + 1000  # first squarefree after 10^7 is 10000001
    snaps = linear_mobius_snapshots(limit, CHECK_CUTOFFS)
    for X in CHECK_CUTOFFS:
        ref = snaps[X]
        ref["X"] = X
        if X not in c_moments:
            fail(f"missing C result for X={X}")
        check_result("linear sieve", ref, c_moments[X], load_c_hist(X))

    print("ALL INDEPENDENT CHECKS PASSED")


if __name__ == "__main__":
    main()
