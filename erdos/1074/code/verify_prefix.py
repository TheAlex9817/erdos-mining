import math
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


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


# Published prefix A064164, n=1..120, last value 139.
with open(os.path.join(BASE, "results", "b064164_prefix.txt")) as f:
    terms = [int(x.split()[1]) for x in f if x.strip()]
print("num terms:", len(terms))
print("first:", terms[:5], "last:", terms[-3:])
assert len(terms) == 120
assert terms == sorted(terms)
assert terms[-1] == 139

# First 10 published witnesses from A064229.
with open(os.path.join(BASE, "results", "b064229_first10.txt")) as f:
    wit = [(int(l.split()[0]), int(l.split()[1])) for l in f if l.strip()]
for idx, p in wit:
    k = terms[idx - 1]
    ok = is_prime(p) and p % k != 1 and (math.factorial(k) + 1) % p == 0
    print(idx, k, p, ok)
    assert ok
print("PREFIX_AND_FIRST_10_WITNESSES_OK")
