#!/usr/bin/env python3
"""Check our 10^9 classification against every documented OEIS cluster-prime datum.

The full 491 MB noncluster list is omitted from the repository (GitHub file-size
limit); the compact package keeps the complete cluster list, the first/last
10,000 noncluster primes, checkpoints.csv (produced by the full run) and the
recorded full-list SHA-256 fingerprints in summary.txt.
"""
import bisect, csv, os, sys

DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(DIR)
RES = os.path.join(ROOT, "results")
OEIS = os.path.join(DIR, "oeis")

def read_bfile(name):
    out = []
    for line in open(os.path.join(OEIS, name)):
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        parts = line.split()
        if len(parts) >= 2 and parts[0].isdigit():
            out.append(int(parts[1]))
    return out

cl = [int(x) for x in open(os.path.join(RES, "cluster_primes.txt"))]
nc_first = [int(x) for x in open(os.path.join(RES, "noncluster_first_10000.txt"))]
nc_last = [int(x) for x in open(os.path.join(RES, "noncluster_last_10000.txt"))]
assert cl == sorted(cl) and len(set(cl)) == len(cl)
assert nc_first == sorted(nc_first) and nc_last == sorted(nc_last)
clset = set(cl)
assert not (clset & set(nc_first)) and not (clset & set(nc_last))
assert nc_first[-1] <= 129737 < nc_last[0]

# checkpoints.csv produced by the full run (counts at powers of 10)
cp = {}
with open(os.path.join(RES, "checkpoints.csv")) as f:
    for row in csv.DictReader(f):
        cp[int(row["X"])] = row

A039506 = [3, 23, 99, 420, 1807, 8287, 40017, 202208, 1059807, 5736717,
           31911465, 182019293, 1060723057]
A039507 = [0, 1, 68, 808, 7784, 70210, 624561, 5559246, 49787726, 449315793,
           4086143347, 37425892724, 345004813781]
A121044 = [7, 89, 983, 9931, 99991, 999331, 9997879, 99999551, 999998693,
           9999995363, 99999976319, 999999998533, 9999999954787]
A121045 = [3, 11, 101, 1013, 10141, 100153, 1000193, 10000763, 100000673,
           1000000933, 10000002713, 100000005041, 1000000010489]

ok = True
print("A039506 / A039507: counts < 10^n (documented to n=13)")
for n in range(1, 10):
    x = 10 ** n
    c = bisect.bisect_left(cl, x)
    nc_count = int(cp[x]["noncluster"])
    m1 = (c == A039506[n - 1])
    m2 = (nc_count == A039507[n - 1])
    ok &= m1 and m2
    print(f"  10^{n}: cluster={c} (OEIS {A039506[n-1]}, match={m1}), "
          f"noncluster={nc_count} (OEIS {A039507[n-1]}, match={m2})")

print("A121044: greatest cluster prime < 10^n (documented to n=13)")
for n in range(1, 10):
    got = cl[bisect.bisect_left(cl, 10 ** n) - 1]
    m = (got == A121044[n - 1])
    ok &= m
    print(f"  10^{n}: {got} (OEIS {A121044[n-1]}, match={m})")

print("A121045: least cluster prime > 10^n (documented to n=13)")
for n in range(0, 9):
    got = cl[bisect.bisect_right(cl, 10 ** n)]
    m = (got == A121045[n])
    ok &= m
    print(f"  10^{n}: {got} (OEIS A121045[{n}]={A121045[n]}, match={m})")

b133 = read_bfile("b038133.txt")
b134 = read_bfile("b038134.txt")
m133 = (nc_first[:len(b133)] == b133)
m134 = (cl[:len(b134)] == b134)
ok &= m133 and m134
print(f"A038133 b-file: first {len(b133)} noncluster terms (up to {b133[-1]}) exact match={m133}")
print(f"A038134 b-file: first {len(b134)} cluster terms (up to {b134[-1]}) exact match={m134}")
print("ALL OEIS CHECKS:", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
