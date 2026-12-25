#!/usr/bin/env python3
"""Independent verification for A079008 extension to 10^8."""
import sys, os

def phi(n):
    result = n
    m = n
    d = 2
    while d * d <= m:
        if m % d == 0:
            while m % d == 0:
                m //= d
            result -= result // d
        d += 1 if d == 2 else 2
    if m > 1:
        result -= result // m
    return result

def window_distinct(k, n):
    vals = [phi(k + i) for i in range(n)]
    return len(set(vals)) == n

def load_table(path):
    vals = {}
    with open(path) as f:
        header = f.readline()
        for line in f:
            line = line.strip()
            if not line:
                continue
            n, k = line.split()
            vals[int(n)] = int(k)
    return vals

def main():
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    table_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(base, "results", "a079008_values.tsv")
    vals = load_table(table_path)
    print("loaded", len(vals), "values; max_n", max(vals))

    # OEIS prefix from b-file
    oeis_path = os.path.join(base, "results", "oeis_b079008.txt")
    oeis = {}
    with open(oeis_path) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            n, k = line.split()
            oeis[int(n)] = int(k)
    mism = 0
    for n in range(1, 51):
        if vals.get(n) != oeis.get(n):
            mism += 1
            print("MISMATCH", n, vals.get(n), oeis.get(n))
    print("prefix_1_50_mismatches_vs_oeis", mism)

    # Existing package prefix 51..100 expected values
    expected_51_100 = {
        51:4097,52:4097,53:6929,54:6929,55:6929,56:8827,57:8827,58:11479,59:11479,
        60:14130,61:14130,62:14130,63:14130,64:14130,65:14130,66:14130,67:14131,
        68:14427,69:14427,70:14437,71:14437,72:18755,73:25797,74:25797,75:32963,
        76:32963,77:32963,78:32963,79:32963,80:32963,81:32963,82:32963,83:32963,
        84:32963,85:32963,86:32963,87:32963,88:50896,89:50896,90:50896,91:50896,
        92:50896,93:60089,94:60089,95:64175,96:64175,97:64175,98:64175,99:64175,
        100:64175,
    }
    mism2 = 0
    for n in range(51, 101):
        if vals.get(n) != expected_51_100.get(n):
            mism2 += 1
            print("MISMATCH_51_100", n, vals.get(n), expected_51_100.get(n))
    print("prefix_51_100_mismatches_vs_existing", mism2)

    # Monotonicity
    prev = None
    nonmon = 0
    for n in sorted(vals):
        if prev is not None and vals[n] < prev:
            nonmon += 1
            print("NONMONOTONIC", n)
        prev = vals[n]
    print("monotonic_violations", nonmon)

    # Direct distinctness + minimality sample
    sample_ns = [1, 2, 10, 50, 51, 100] + sorted(set([max(vals)//2 if False else 0])) 
    sample_ns = [1, 2, 10, 50, 51, 100, 200] if 200 in vals else [1, 2, 10, 50, 51, 100]
    if max(vals) >= 300:
        sample_ns.append(300)
    sample_ns.append(max(vals))
    sample_ns = sorted(set(sample_ns))
    bad = 0
    for n in sample_ns:
        k = vals[n]
        if k + n - 1 > 100_000_000:
            print("SKIP_OUT_OF_BOUND", n, k)
            continue
        ok = window_distinct(k, n)
        if not ok:
            bad += 1
            print("NOT distinct", n, k)
        if k > 1:
            ok2 = window_distinct(k - 1, n)
            if ok2:
                bad += 1
                print("MINIMALITY FAIL", n, k)
    print("sample_checked", len(sample_ns), "bad", bad, "ns", sample_ns)

    # Max run witness
    # read max_run.txt
    maxrun_path = os.path.join(base, "results", "max_run.txt")
    print("--- max_run.txt ---")
    with open(maxrun_path) as f:
        print(f.read().strip())

    # Boundary: every a(n) window fits?
    out_of_bound = 0
    for n, k in vals.items():
        if k + n - 1 > 100_000_000:
            out_of_bound += 1
    print("a_values_with_window_past_1e8", out_of_bound)

if __name__ == "__main__":
    main()

