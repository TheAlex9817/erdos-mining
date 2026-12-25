#!/usr/bin/env python3
"""Independent verification for A079008 extension to N = 400,000,000 (1004d)."""
import os, sys

BOUND = 400_000_000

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
        f.readline()
        for line in f:
            line = line.strip()
            if not line:
                continue
            n, k = line.split()
            vals[int(n)] = int(k)
    return vals

def load_records(path):
    recs = []
    with open(path) as f:
        f.readline()
        for line in f:
            line = line.strip()
            if not line:
                continue
            k, rl = line.split()
            recs.append((int(k), int(rl)))
    return recs

def main():
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    vals = load_table(os.path.join(base, "results", "a079008_values.tsv"))
    print("loaded", len(vals), "values; max_n", max(vals))

    # 1) OEIS prefix n=1..50
    oeis = {}
    with open(os.path.join(base, "results", "oeis_b079008.txt")) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            a, b = line.split()
            oeis[int(a)] = int(b)
    m1 = sum(1 for n in range(1, 51) if vals.get(n) != oeis.get(n))
    print("prefix_1_50_mismatches_vs_oeis", m1)

    # 2) Prefix against prior 2e8 package (1004c)
    prior = load_table(os.path.join(base, "results", "reference_1004c_2e8_values.tsv"))
    m2 = sum(1 for n in sorted(prior) if vals.get(n) != prior[n])
    print("prefix_1_%d_mismatches_vs_1004c" % max(prior), m2, "compared", len(prior))

    # 3) Monotonicity
    prev = None
    nonmon = 0
    for n in sorted(vals):
        if prev is not None and vals[n] < prev:
            nonmon += 1
            print("NONMONOTONIC", n)
        prev = vals[n]
    print("monotonic_violations", nonmon)

    # 4) Direct phi distinctness + minimality samples: prior endpoints,
    #    first few new n, and the largest new record runs/max n.
    recs = load_records(os.path.join(base, "results", "record_runs.tsv"))
    recs_new = [(k, rl) for (k, rl) in recs if k > 167_135_079]
    max_n = max(vals)
    sample_ns = sorted(set([1, 2, 10, 50, 51, 100, 200, 300, 400, 489, 490, 491,
                            500, 518, 533, 550, 573, 574, 575, 600, max_n]))
    for n in range(max_n, max_n - 10, -1):
        sample_ns.append(n)
    for k, rl in recs_new:
        for n in range(max(1, rl - 2), min(rl + 1, max_n) + 1):
            if vals.get(n) == k:
                sample_ns.append(n)
    sample_ns = sorted(set(n for n in sample_ns if 1 <= n <= max_n))
    bad = 0
    for n in sample_ns:
        k = vals[n]
        if k + n - 1 > BOUND:
            continue
        if not window_distinct(k, n):
            bad += 1; print("NOT_DISTINCT", n, k)
        if k > 1 and window_distinct(k - 1, n):
            bad += 1; print("MINIMALITY_FAIL", n, k)
    print("sample_checked", len(sample_ns), "bad", bad, "first_last", sample_ns[0], sample_ns[-1])

    # 5) Boundary: every a(n) window fits within N, and n sequential
    out_of_bound = sum(1 for n, k in vals.items() if k + n - 1 > BOUND)
    sequential = sorted(vals) == list(range(1, max(vals) + 1))
    print("out_of_bound", out_of_bound, "sequential_1_to_max", sequential)

    ok = (m1 == 0 and m2 == 0 and nonmon == 0 and bad == 0 and
          out_of_bound == 0 and sequential and len(vals) == max(vals))
    print("ALL CHECKS PASSED" if ok else "CHECKS FAILED")
    sys.exit(0 if ok else 1)

if __name__ == "__main__":
    main()
