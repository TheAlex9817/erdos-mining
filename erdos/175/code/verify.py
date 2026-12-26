#!/usr/bin/env python3
"""Independent verification for the Erdős 175 f(n) census.

Verification methods used here are deliberately different from compute.py:
  - Legendre's formula v_p(C(2n,n)) = sum_k (floor(2n/p^k)-2 floor(n/p^k))
  - a fresh prime sieve (simple Eratosthenes, not SPF)
  - full recompute for small n and a deterministic random sample
  - valuation check of the recorded witness for EVERY n in the table
"""
import csv
import json
import math
import os
import random
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS = os.path.join(ROOT, "results")
TABLE = os.path.join(RESULTS, "f_table.csv")
STATS = os.path.join(RESULTS, "stats.json")

def fail(msg):
    print("FAIL:", msg)
    sys.exit(1)

def main():
    if not os.path.exists(TABLE):
        fail("missing f_table.csv")

    rows = {}
    order = []
    with open(TABLE, newline="") as fh:
        r = csv.reader(fh)
        header = next(r)
        assert header == ["n", "f_n", "witness_prime"], header
        for row in r:
            n = int(row[0]); f = int(row[1]); p = int(row[2])
            rows[n] = (f, p)
            order.append(n)

    N = max(rows)
    print("loaded", len(rows), "rows, N =", N)

    # prime sieve up to 2N
    limit = 2 * N
    sieve = bytearray([1]) * (limit + 1)
    sieve[0:2] = b"\x00\x00"
    for i in range(2, int(limit**0.5) + 1):
        if sieve[i]:
            step = i
            start = i * i
            sieve[start:limit+1:step] = b"\x00" * (((limit - start) // step) + 1)
    primes = [i for i in range(2, limit + 1) if sieve[i]]
    print("primes up to", limit, ":", len(primes))

    def vp_central(n, p):
        e = 0
        pk = p
        while pk <= 2 * n:
            e += (2 * n) // pk - 2 * (n // pk)
            pk *= p
        return e

    # 1. witness valuation for every row
    bad = 0
    for n, (f, p) in rows.items():
        if vp_central(n, p) != f:
            bad += 1
            if bad <= 10:
                print("witness mismatch at", n, "recorded", f, "actual", vp_central(n, p))
    if bad:
        fail(f"{bad} witness valuations wrong")
    print("PASS: witness valuation matches recorded f for all", len(rows), "rows")

    def f_legendre(n):
        best = 0
        wit = 1
        for p in primes:
            if p > 2 * n:
                break
            v = vp_central(n, p)
            if v > best or (v == best and p < wit):
                best = v
                wit = p
        return best, wit

    # 2. full recompute for small n
    SMALL = min(2000, N)
    mism = 0
    for n in range(1, SMALL + 1):
        bf, bp = f_legendre(n)
        if (bf, bp) != rows[n]:
            mism += 1
            if mism <= 10:
                print("small mismatch", n, "legendre", bf, bp, "table", rows[n])
    if mism:
        fail(f"{mism} mismatches among n<= {SMALL}")
    print(f"PASS: full Legendre recompute agrees for n=1..{SMALL}")

    # 3. deterministic random sample
    rng = random.Random(175)
    sample_size = 500
    sample = sorted(rng.sample(range(1, N + 1), sample_size))
    mism = 0
    for idx, n in enumerate(sample):
        bf, bp = f_legendre(n)
        if bf != rows[n][0]:
            mism += 1
            if mism <= 10:
                print("sample mismatch", n, "legendre", bf, "table", rows[n][0])
        if idx % 100 == 0:
            print("sample progress", idx, "/", sample_size, flush=True)
    if mism:
        fail(f"{mism} mismatches in random sample")
    print(f"PASS: Legendre recompute agrees for {sample_size} random n")

    # 4. records consistency
    # recompute running maxima from table
    rmax = 0
    recs = []
    for n in sorted(rows):
        f = rows[n][0]
        if f > rmax:
            rmax = f
            recs.append((n, f, rows[n][1]))
    # compare to stats if present
    if os.path.exists(STATS):
        st = json.load(open(STATS))
        if st.get("running_max_f") != rmax:
            fail("stats running_max_f mismatch")
        if st.get("running_argmax_n") != recs[-1][0]:
            fail("stats argmax mismatch")
    print("PASS: running maxima consistent, final max f =", rmax, "at n =", recs[-1][0])

    # 5. min ratio check
    if os.path.exists(STATS):
        st = json.load(open(STATS))
        mr_n = st["min_ratio_n"]
        mr_f = st["f_at_min_ratio"]
        # verify f at that n
        if rows[mr_n][0] != mr_f:
            fail("min ratio f mismatch")
        # verify it is indeed minimal ratio among a sample? At least check value
        print("min ratio n =", mr_n, "f =", mr_f, "ratio =", mr_f / math.log(mr_n))

    print("ALL CHECKS PASSED")

if __name__ == "__main__":
    main()
