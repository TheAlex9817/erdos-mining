import json
import math
import os
import re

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


def parse_batch(path):
    found = {}
    with open(path, "r") as f:
        for line in f:
            m = re.match(r"k=(\d+) (.*)$", line.strip())
            if not m:
                continue
            k = int(m.group(1))
            rest = m.group(2)
            facs = []
            if rest.startswith("factors<1e6: ["):
                inner = rest[len("factors<1e6: [") :].rsplit("]", 1)[0]
                for part in inner.split("; "):
                    a, _ = part.split(", ")
                    facs.append(int(a))
            elif not rest.startswith("no factor<1e6"):
                raise ValueError(f"unparsed line for k={k}: {rest[:80]}")
            found[k] = facs
    return found


found = parse_batch(os.path.join(BASE, "logs", "batch_trial_division.out"))
new_terms = json.load(open(os.path.join(BASE, "results", "new_terms.json")))
unresolved = json.load(open(os.path.join(BASE, "results", "unresolved.json")))["unresolved_k"]
new = {rec["k"]: rec["p"] for rec in new_terms}

expected = {}
for k, facs in found.items():
    bad = [p for p in facs if p % k != 1]
    if bad:
        expected[k] = min(bad)

errors = 0
if set(found) != set(range(140, 201)):
    print("range mismatch")
    errors += 1
if set(new) != set(expected):
    print("new_terms mismatch", sorted(set(expected) - set(new)), sorted(set(new) - set(expected)))
    errors += 1
for k, p in new.items():
    if not is_prime(p):
        print("not prime", k, p)
        errors += 1
    if (math.factorial(k) + 1) % p != 0:
        print("not divisor", k, p)
        errors += 1
    if p % k == 1:
        print("bad residue", k, p)
        errors += 1
    if expected.get(k) != p:
        print("witness mismatch", k, p, expected.get(k))
        errors += 1
if set(unresolved) | set(new) != set(found):
    print("unresolved/new do not partition range")
    errors += 1
if set(unresolved) & set(new):
    print("overlap unresolved/new")
    errors += 1
if errors:
    print("CLASSIFICATION_FAILED", errors)
    raise SystemExit(1)
print("checked", len(found), "values k=140..200;", len(new), "EHS witnesses;", len(unresolved), "unresolved")
print("CLASSIFICATION_OK")
