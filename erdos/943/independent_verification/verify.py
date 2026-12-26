#!/usr/bin/env python3
"""Independent verification for Erdos #943 census."""
import csv, os, math, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from erdos_ref import is_squarefree, powerful_up_to, count_r

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS = os.path.join(BASE, "results")
SRC_OEIS = os.path.join(BASE, "logs", "sources", "oeis_b085252.txt")

def is_squarefree(n):
    if n <= 1:
        return True
    d = 2
    while d * d <= n:
        if n % d == 0:
            n //= d
            if n % d == 0:
                return False
        d += 1 if d == 2 else 2
    return True

def count_records(X):
    P = powerful_up_to(X)
    r = [0] * (X + 1)
    nP = len(P)
    for i in range(nP):
        a = P[i]
        for j in range(i, nP):
            s = a + P[j]
            if s > X:
                break
            r[s] += 1
    # running records
    recs = []
    running = 0
    for n in range(1, X + 1):
        if r[n] > running:
            running = r[n]
            recs.append((n, r[n]))
    maxr = max(r[1:]) if X >= 1 else 0
    argmax = r.index(maxr) if maxr in r else 0
    # first max
    for n in range(1, X + 1):
        if r[n] == maxr:
            argmax = n
            break
    return P, r, recs, maxr, argmax

def main():
    ok = True
    # 1. Verify powerful_numbers.txt
    X = None
    summary_path = os.path.join(RESULTS, "summary.txt")
    with open(summary_path) as f:
        for line in f:
            if line.startswith("X="):
                X = int(line.strip().split("=")[1])
    print("X from summary:", X)
    P_file = []
    with open(os.path.join(RESULTS, "powerful_numbers.txt")) as f:
        for line in f:
            line = line.strip()
            if line:
                P_file.append(int(line))
    P_ind = powerful_up_to(X)
    if P_file != P_ind:
        print("FAIL: powerful_numbers.txt != independent enumeration")
        # show diff sizes
        print("file", len(P_file), "ind", len(P_ind))
        ok = False
    else:
        print("OK: powerful numbers match independent enumeration (n=%d)" % len(P_file))

    # 2. Verify records.csv running-max property and recompute prefix up to 1e6
    recs_file = []
    with open(os.path.join(RESULTS, "records.csv")) as f:
        reader = csv.reader(f)
        header = next(reader)
        for row in reader:
            if not row:
                continue
            recs_file.append((int(row[0]), int(row[1])))
    # monotonic n and r
    prev_n = 0
    prev_r = 0
    for n, rv in recs_file:
        if not (n > prev_n and rv > prev_r):
            print("FAIL: records not strictly increasing:", n, rv)
            ok = False
        prev_n, prev_r = n, rv
    print("OK: records.csv strictly increasing (%d records)" % len(recs_file))

    # 3. Independent recompute up to min(X, 1_000_000)
    Xv = min(X, 1_000_000)
    P, r, recs, maxr, argmax = count_records(Xv)
    # compare records prefix
    file_prefix = [(n, rv) for (n, rv) in recs_file if n <= Xv]
    if file_prefix != recs:
        print("FAIL: record prefix mismatch up to", Xv)
        print("file:", file_prefix[-5:])
        print("ind :", recs[-5:])
        ok = False
    else:
        print("OK: records match independent recompute up to %d (%d records)" % (Xv, len(recs)))

    # 4. OEIS prefix check up to 10000
    if os.path.exists(SRC_OEIS):
        oeis = {}
        with open(SRC_OEIS) as f:
            for line in f:
                parts = line.split()
                if len(parts) >= 2:
                    oeis[int(parts[0])] = int(parts[1])
        Xo = min(10000, X)
        Po, ro, _, _, _ = count_records(Xo) if False else (None, None, None, None, None)
        # recompute r up to 10000
        Po = powerful_up_to(Xo)
        ro = [0] * (Xo + 1)
        for i in range(len(Po)):
            a = Po[i]
            for j in range(i, len(Po)):
                s = a + Po[j]
                if s > Xo:
                    break
                ro[s] += 1
        mism = 0
        for n in range(1, Xo + 1):
            if oeis.get(n) != ro[n]:
                mism += 1
                if mism <= 5:
                    print("OEIS mismatch at", n, "oeis", oeis.get(n), "recomputed", ro[n])
        if mism == 0:
            print("OK: recomputed r(n) matches OEIS A085252 for n<= %d" % Xo)
        else:
            print("FAIL: %d mismatches vs OEIS" % mism)
            ok = False

    # 5. Summary consistency
    with open(summary_path) as f:
        summ = dict(line.strip().split("=", 1) for line in f if "=" in line)
    if int(summ["num_powerful"]) != len(P_file):
        print("FAIL: num_powerful mismatch")
        ok = False
    else:
        print("OK: num_powerful consistent")

    print("RESULT:", "PASS" if ok else "FAIL")
    sys.exit(0 if ok else 1)

if __name__ == "__main__":
    main()
PY