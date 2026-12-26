#!/usr/bin/env python3
"""Compute f(n)=max_p v_p(C(2n,n)) and a witnessing prime for 1<=n<=N.

Uses the multiplicative recurrence C(2(n+1),n+1)=C(2n,n)*2(2n+1)/(n+1)
and smallest-prime-factor (SPF) factorisation.  Exponent multisets are
maintained so f(n) and a witness are available in O(1) amortised per n.
"""
import csv
import json
import math
import os
import sys

N = int(os.environ.get("N", "1000000"))
OUT_DIR = os.environ.get("OUT_DIR", "results")
os.makedirs(OUT_DIR, exist_ok=True)

M = 2 * N

# SPF sieve
spf = list(range(M + 1))
i = 2
while i * i <= M:
    if spf[i] == i:
        for j in range(i * i, M + 1, i):
            if spf[j] == j:
                spf[j] = i
    i += 1

def factor(x):
    d = {}
    while x > 1:
        p = spf[x]
        c = 0
        while x % p == 0:
            x //= p
            c += 1
        d[p] = c
    return d

# exponent storage
exp = [0] * (M + 1)          # exp[p] for primes p (0 otherwise)
at_exp = [set()]               # at_exp[e] = set of primes with exponent e (e>=1; index 0 unused)
max_e = 0

def ensure(e):
    while len(at_exp) <= e:
        at_exp.append(set())

def add_prime(p, delta):
    global max_e
    old = exp[p]
    new = old + delta
    if old > 0:
        at_exp[old].discard(p)
    if new > 0:
        ensure(new)
        at_exp[new].add(p)
    exp[p] = new
    if new > max_e:
        max_e = new
    while max_e > 0 and (max_e >= len(at_exp) or not at_exp[max_e]):
        max_e -= 1

def apply_number(x, sign):
    for p, c in factor(x).items():
        add_prime(p, sign * c)

# current n = 0, C(0,0)=1
cur = 0

table_path = os.path.join(OUT_DIR, "f_table.csv")
stats_path = os.path.join(OUT_DIR, "stats.json")

records = []          # (n, f, witness)
running_max_f = 0
running_argmax = None
dist = {}             # f -> count
largest_for_f = {}    # f -> largest n
min_ratio = None
min_ratio_n = None

# dyadic block minima: block [2^k, 2^(k+1)-1]
block_min = {}        # k -> min f in block
block_wit = {}        # k -> n attaining min

with open(table_path, "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["n", "f_n", "witness_prime"])
    for target in range(1, N + 1):
        # update from cur to cur+1
        apply_number(2, +1)
        apply_number(2 * cur + 1, +1)
        apply_number(cur + 1, -1)
        cur += 1
        n = cur
        f = max_e
        wit = min(at_exp[f]) if f > 0 and at_exp[f] else 1
        w.writerow([n, f, wit])

        # stats
        dist[f] = dist.get(f, 0) + 1
        if f > running_max_f:
            running_max_f = f
            running_argmax = n
            records.append((n, f, wit))
        if f not in largest_for_f or n > largest_for_f[f]:
            largest_for_f[f] = n
        if n >= 5:
            ratio = f / math.log(n)
            if min_ratio is None or ratio < min_ratio:
                min_ratio = ratio
                min_ratio_n = n
        k = n.bit_length() - 1   # floor(log2 n)
        if k not in block_min or f < block_min[k]:
            block_min[k] = f
            block_wit[k] = n

stats = {
    "N": N,
    "running_max_f": running_max_f,
    "running_argmax_n": running_argmax,
    "witness_at_argmax": None,
    "min_ratio_f_over_ln_n": min_ratio,
    "min_ratio_n": min_ratio_n,
    "f_at_min_ratio": None,
    "distribution_f": {str(k): v for k, v in sorted(dist.items())},
    "largest_n_for_f": {str(k): v for k, v in sorted(largest_for_f.items())},
    "records": [{"n": n, "f": f, "witness": p} for (n, f, p) in records],
    "dyadic_block_min": {str(k): {"min_f": block_min[k], "witness_n": block_wit[k]} for k in sorted(block_min)},
}
# fill f at min ratio
# recompute quickly from table? We'll set by scanning? Instead store during loop: adjust
# We'll re-open? Simpler: track f_minratio
# (already have min_ratio_n; need f). We'll augment: store in a variable.
# We'll patch: add tracking now by re-running not needed; instead modify code? We'll just compute from records? Not guaranteed.
# To avoid missing, we track an extra dict:
pass

# Need f at min ratio and witness at argmax: recompute by re-reading table tail? We'll instead store during loop.
# Rework: We'll save an extra small file with these two values by tracking variables.
# (The above loop didn't store f for min_ratio_n or witness for argmax except records includes argmax record.)
# records contains argmax entry, so witness_at_argmax = records[-1][2] if argmax is last record (it is, since max increases).
stats["witness_at_argmax"] = records[-1][2] if records else None
# f at min_ratio: find in table? We'll track separately by adding variable now is too late. Use a second pass over csv? Instead compute here by reading file.
import csv as _csv
with open(table_path) as fh:
    r = _csv.reader(fh)
    next(r)
    for row in r:
        if int(row[0]) == min_ratio_n:
            stats["f_at_min_ratio"] = int(row[1])
            break

with open(stats_path, "w") as fh:
    json.dump(stats, fh, indent=2)

# records file
with open(os.path.join(OUT_DIR, "records.csv"), "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["n", "f_n", "witness_prime"])
    for (n, f, p) in records:
        w.writerow([n, f, p])

print("done N=", N, "max_f=", running_max_f, "min_ratio=", min_ratio, "at", min_ratio_n)
