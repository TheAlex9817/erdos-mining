import json
import math
import os

base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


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


data = json.load(open(os.path.join(base, "results", "new_terms.json")))
ok = 0
for rec in data:
    k = rec["k"]
    p = rec["p"]
    assert rec["status"] == "EHS"
    assert is_prime(p), (k, p)
    n = math.factorial(k) + 1
    assert n % p == 0, (k, p)
    assert p % k != 1, (k, p)
    ok += 1
    print("OK", k, p)
print("verified", ok, "new EHS terms")
if ok != len(data):
    raise SystemExit(1)
