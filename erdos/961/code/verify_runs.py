#!/usr/bin/env python3
import csv, os, sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(BASE, "results")

def largest_prime_factor(n):
    if n <= 1:
        return n
    d = 2
    best = 1
    while d * d <= n:
        while n % d == 0:
            best = d
            n //= d
        d += 1 if d == 2 else 2
    if n > 1:
        best = n
    return best

def main():
    fk_csv = os.path.join(RES, "fk_1_to_500_bound_1e7.csv")
    oeis_txt = os.path.join(RES, "oeis_A213253_bfile.txt")
    comp = {}
    with open(fk_csv) as f:
        for row in csv.DictReader(f):
            comp[int(row["k"])] = int(row["f(k)"])
    oeis = {}
    with open(oeis_txt) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            a, b = line.split()
            oeis[int(a)] = int(b)
    mism = sum(1 for k in range(1, 269) if comp.get(k) != oeis.get(k))
    print("prefix mismatches k=1..268:", mism)

    # verify claimed maximal runs are k-smooth
    runs = [(269, 524, 17), (443, 1328, 18), (449, 888, 19)]
    ok = True
    for k, start, length in runs:
        for x in range(start, start + length):
            if largest_prime_factor(x) > k:
                ok = False
                print("FAIL smoothness", k, x)
    print("claimed runs all k-smooth:", ok)

    # boundary checks: neighbors immediately outside each run must be non-smooth
    for k, start, length in runs:
        for x in (start - 1, start + length):
            if x > k:
                lpf = largest_prime_factor(x)
                print(f"k={k} neighbor {x} LPF={lpf} (>k? {lpf > k})")

if __name__ == "__main__":
    main()
