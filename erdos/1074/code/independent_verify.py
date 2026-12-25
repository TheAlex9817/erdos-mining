"""
Independent verification of EHS witnesses.
Input: results/new_terms.json (list of {k, p, status})
Checks: p prime, p | k!+1, p % k != 1 for EHS; prints verified count.
"""
import json
import math
import sys


def is_prime(n):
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


def check_ehs(k, p):
    assert is_prime(p), f"{p} not prime"
    n = math.factorial(k) + 1
    assert n % p == 0, f"p does not divide k!+1 for k={k}"
    assert p % k != 1, f"p % k == 1 for k={k}"
    return True


if __name__ == "__main__":
    path = sys.argv[1]
    data = json.load(open(path))
    ok = 0
    for rec in data:
        if rec.get("status") == "EHS":
            check_ehs(rec["k"], rec["p"])
            ok += 1
            print("OK EHS", rec["k"], rec["p"])
    print("verified", ok)
    if ok != sum(1 for r in data if r.get("status") == "EHS"):
        raise SystemExit(1)
