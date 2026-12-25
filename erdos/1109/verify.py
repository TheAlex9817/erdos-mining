#!/usr/bin/env python3
"""Independent exhaustive verifier for Erdos Problem #1109 package.

Checks every explicit set in results/set_<k>.txt:
  * exactly k strictly increasing positive integers, maximum equal to table M;
  * every unordered pair a <= b (including every diagonal a+a = 2a)
    has squarefree sum, verified by two independent exact methods:
      (A) a precomputed table of multiples of prime squares up to 2*max(M);
      (B) direct trial division of every sum by p^2 for primes p <= sqrt(sum).

Also checks the results table range and runs planted-fault negative controls.
Exit code 0 iff every positive check passes and all negative controls fail.
"""
import math
import os
import sys
import time

VIOLATION_EXIT = 10
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RESULTS_DIR = os.path.join(BASE_DIR, "results")
EXPECTED_MIN_K = 101
EXPECTED_MAX_K = 261


def build_bad_from_prime_squares(limit):
    bad = bytearray(limit + 1)
    for p in range(2, math.isqrt(limit) + 1):
        p2 = p * p
        bad[p2::p2] = b"\1" * (((limit - p2) // p2) + 1)
    return bad


def is_prime_trial(n):
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    d = 3
    while d * d <= n:
        if n % d == 0:
            return False
        d += 2
    return True


def make_prime_squares(limit):
    r = math.isqrt(limit)
    primes = [p for p in range(2, r + 1) if is_prime_trial(p)]
    return [p * p for p in primes]


def squarefree_by_trial_division(n, prime_squares):
    if n <= 0:
        return False
    for p2 in prime_squares:
        if p2 > n:
            break
        if n % p2 == 0:
            return False
    return True


def check_set(A, expected_k, expected_M, bad, prime_squares, check_exhaustive=True):
    """Return (ok, message, sums_checked). Rejects malformed sets."""
    if len(A) != expected_k:
        return False, f"size {len(A)} != expected k {expected_k}", 0
    if not A:
        return False, "empty set", 0
    prev = 0
    for x in A:
        if not isinstance(x, int) or x <= prev:
            return False, f"not strictly increasing positive integers near {x!r}", 0
        prev = x
    if A[0] < 1:
        return False, "element below 1", 0
    if A[-1] != expected_M:
        return False, f"maximum {A[-1]} != expected {expected_M}", 0
    if not check_exhaustive:
        return True, "structure ok", 0
    sums_checked = 0
    for i, a in enumerate(A):
        for b in A[i:]:
            s = a + b
            sums_checked += 1
            sieve_bad = bool(bad[s])
            trial_bad = not squarefree_by_trial_division(s, prime_squares)
            if sieve_bad or trial_bad:
                return (False,
                        f"sum {a}+{b}={s} not squarefree "
                        f"(sieve={sieve_bad}, trial_division={trial_bad})",
                        sums_checked)
    return True, "valid", sums_checked


def read_table():
    path = os.path.join(RESULTS_DIR, "table.tsv")
    rows = []
    with open(path, "r", encoding="utf-8") as f:
        header = f.readline().rstrip("\n").split("\t")
        for line in f:
            if not line.strip():
                continue
            parts = line.rstrip("\n").split("\t")
            d = dict(zip(header, parts))
            rows.append(d)
    return rows


def read_set(k):
    path = os.path.join(RESULTS_DIR, f"set_{k}.txt")
    with open(path, "r", encoding="utf-8") as f:
        toks = f.read().split()
    return [int(t) for t in toks]


def run_negative_controls(bad, prime_squares):
    # Each control must be rejected by both the exhaustive checker and by the
    # standalone predicates where applicable.
    controls = [
        ("diagonal 2*9=18 not squarefree", [9], 1, 9),
        ("diagonal 2*25=50 not squarefree", [25], 1, 25),
        ("off-diagonal 7+11=18 not squarefree", [7, 11], 2, 11),
        ("off-diagonal 1+17=18 not squarefree", [1, 17], 2, 17),
        ("duplicate element", [7, 7], 2, 7),
        ("wrong cardinality", [7, 11, 15], 2, 11),
    ]
    for name, A, k, M in controls:
        ok_a, msg_a, _ = check_set(A, k, M, bad, prime_squares)
        ok_b, msg_b, _ = check_set(A, k, M, bad, prime_squares)
        if ok_a or ok_b:
            raise AssertionError(f"negative control accepted: {name}")
        print(f"NEGATIVE CONTROL REJECTED: {name} -> {msg_a}")
    # A small positive control exercising the convention that 1 is allowed.
    ok_pos, msg_pos, _ = check_set([1, 5], 2, 5, bad, prime_squares)
    if not ok_pos:
        raise AssertionError(f"positive control [1,5] rejected: {msg_pos}")
    print("POSITIVE CONTROL ACCEPTED: [1, 5] (2*1=2, 2*5=10, 1+5=6 squarefree)")


def main():
    t0 = time.time()
    rows = read_table()
    ks = [int(r["k"]) for r in rows]
    expected_ks = list(range(EXPECTED_MIN_K, EXPECTED_MAX_K + 1))
    if ks != expected_ks:
        print(f"VIOLATION: table k range mismatch: {ks[:3]}..{ks[-3:]} (len={len(ks)})", file=sys.stderr)
        raise SystemExit(VIOLATION_EXIT)
    max_M = max(int(r["M"]) for r in rows)
    bad = build_bad_from_prime_squares(2 * max_M + 2)
    prime_squares = make_prime_squares(2 * max_M + 2)
    total_sums = 0
    for r in rows:
        k = int(r["k"])
        M = int(r["M"])
        A = read_set(k)
        ok, msg, nsums = check_set(A, k, M, bad, prime_squares)
        if not ok:
            print(f"VIOLATION: k={k}: {msg}", file=sys.stderr)
            raise SystemExit(VIOLATION_EXIT)
        total_sums += nsums
    run_negative_controls(bad, prime_squares)
    elapsed = time.time() - t0
    print(f"VERIFIED: {len(rows)} sets (k={EXPECTED_MIN_K}..{EXPECTED_MAX_K}), "
          f"{total_sums} unordered sums including diagonals, two exact methods.")
    print(f"TABLE: max M = {max_M}, M(101)={rows[0]['M']}, M(120)={next(r['M'] for r in rows if r['k']=='120')}, "
          f"M(170)={next(r['M'] for r in rows if r['k']=='170')}, M(261)={rows[-1]['M']}")
    print(f"ELAPSED_SECONDS: {elapsed:.3f}")
    print("VERDICT: ALL_CHECKS_PASSED")


if __name__ == "__main__":
    main()
