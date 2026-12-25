import csv
import gzip
import json
import math
import os
import random
import sys

N = 10000
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TABLE = os.path.join(ROOT, "results", "p_table.csv.gz")
SUMMARY = os.path.join(ROOT, "results", "census_summary.json")
OLD_TABLE = os.path.join(os.path.dirname(ROOT), "683", "results", "p_table.csv.gz")

spf = list(range(N + 1))
for i in range(2, int(N ** 0.5) + 1):
    if spf[i] == i:
        for j in range(i * i, N + 1, i):
            if spf[j] == j:
                spf[j] = i
primes = [p for p in range(2, N + 1) if spf[p] == p]

def vp_factorial(n, p):
    v = 0
    pk = p
    while pk <= n:
        v += n // pk
        pk *= p
    return v

def P_legendre(n, k):
    best = 1
    for p in primes:
        if p > n:
            break
        v = vp_factorial(n, p) - vp_factorial(k, p) - vp_factorial(n - k, p)
        if v > 0 and p > best:
            best = p
    return best

# prefix check against existing package
prefix_mism = 0
prefix_checked = 0
if os.path.exists(OLD_TABLE):
    old_out = {}
    with gzip.open(OLD_TABLE, "rt", newline="") as gz:
        r = csv.reader(gz)
        header = next(r)
        assert header == ["n", "k", "P"], header
        for row in r:
            n, k, P = int(row[0]), int(row[1]), int(row[2])
            if n <= 5000:
                old_out[(n, k)] = P
    new_out_prefix = {}
    with gzip.open(TABLE, "rt", newline="") as gz:
        r = csv.reader(gz)
        header = next(r)
        assert header == ["n", "k", "P"], header
        for row in r:
            n, k, P = int(row[0]), int(row[1]), int(row[2])
            if n <= 5000:
                new_out_prefix[(n, k)] = P
    for key in old_out:
        prefix_checked += 1
        if old_out[key] != new_out_prefix.get(key):
            prefix_mism += 1
            if prefix_mism <= 10:
                print("PREFIX MISMATCH", key, old_out[key], new_out_prefix.get(key))
    print(f"Prefix n<=5000 checked: {prefix_checked}, mismatches: {prefix_mism}")

with open(SUMMARY, "r") as f:
    summary = json.load(f)
top50 = summary["top50_smallest_c"]
extremals = [(int(n), int(k), int(P)) for (_, n, k, P) in top50]
assert len(extremals) == 50

controls = [
    (10, 3, 5),
    (8, 4, 7),
    (6, 3, 5),
    (12, 5, 11),
    (20, 10, 19),
    (7, 3, 7),
    (5, 2, 5),
    (4, 2, 3),
]

random.seed(12345)
pairs = []
for _ in range(2000):
    n = random.randint(4, N)
    k = random.randint(1, n // 2)
    pairs.append((n, k))

exc_file = os.path.join(ROOT, "results", "sylvester_exceptions.json")
extra = []
if os.path.exists(exc_file):
    extra = [tuple(x) for x in json.load(open(exc_file))]

needed = set(pairs)
needed.update((n, k) for (n, k, _) in controls)
needed.update((n, k) for (n, k, _) in extremals)
needed.update((n, k) for (n, k, _) in extra)

out = {}
row_count = 0
with gzip.open(TABLE, "rt", newline="") as gz:
    r = csv.reader(gz)
    header = next(r)
    assert header == ["n", "k", "P"], header
    for row in r:
        row_count += 1
        n, k, P = int(row[0]), int(row[1]), int(row[2])
        if (n, k) in needed:
            out[(n, k)] = P

assert row_count == summary["total_pairs"], (row_count, summary["total_pairs"])
print("Row count OK:", row_count)

errors = 0
print("Positive controls:")
for n, k, exp in controls:
    got = P_legendre(n, k)
    tab = out.get((n, k))
    ok = got == exp == tab
    print(f"  C({n},{k}) P={got} expected {exp} table {tab} {'OK' if ok else 'FAIL'}")
    if not ok:
        errors += 1

mism = 0
for (n, k) in pairs:
    got = P_legendre(n, k)
    tab = out.get((n, k))
    if tab is None or got != tab:
        mism += 1
        if mism <= 10:
            print("RANDOM MISMATCH", n, k, "legendre", got, "table", tab)
print(f"Random sample mismatches: {mism}/{len(pairs)}")
errors += mism

emism = 0
for (n, k, P) in extremals:
    got = P_legendre(n, k)
    tab = out.get((n, k))
    if tab != P or got != P:
        emism += 1
        if emism <= 10:
            print("EXTREMAL MISMATCH", n, k, "expected", P, "legendre", got, "table", tab)
print(f"Extremal sample mismatches: {emism}/{len(extremals)}")
errors += emism

n, k, P = summary["min_c_pair"]
cval = math.log(P) / math.log(k) - 1.0
print("Binding c upper bound:", repr(cval))
if abs(cval - summary["min_c_estimate"]) > 1e-15:
    print("FAIL: min_c_estimate mismatch")
    errors += 1

bad = 0
for (n, k) in pairs:
    if P_legendre(n, k) <= k:
        bad += 1
print("Sylvester violations in sample:", bad)
errors += bad

print("Sylvester exceptions count:", summary["sylvester_exceptions_count"])

if prefix_mism:
    errors += prefix_mism

if errors:
    print("VERIFICATION_FAILED", errors)
    sys.exit(1)
print("ALL_CHECKS_PASS")
