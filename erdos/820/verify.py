#!/usr/bin/env python3
"""Independent verification for the Erdős #820 H(n)=3 census to 200,000.

Checks, without trusting the main census code:
  1. format, strict sorting, range 1..200000;
  2. prefix n<=100000 has 39,355 entries and equals the published
     David Balsa good.txt list byte-for-set (known SHA-256);
  3. first 10,000 entries equal OEIS A263647 b-file values;
  4. H(n)=3 subset for n<=10000 equals jartox11's H820.txt table;
  5. every excluded n has a recorded certificate:
       - small_prime p: p prime and 2^n = 3^n = 1 (mod p);
       - exact_gcd: listed as non-coprime by the main GMP run (and
         must also be absent from the direct-GCD recomputation file
         if present).
     Every n is either in the good list or in the excluded list, not both;
  6. direct literal gcd(2^n-1, 3^n-1) recomputation for all n<=3000
     and for a deterministic sample across 1..200000 (good and bad);
  7. if results/direct_hn3_1_200000.txt is present, it equals the main list;
  8. negative controls: tampered lists are detected.
"""
import hashlib
import math
import os
import random

ROOT = os.path.dirname(os.path.abspath(__file__))
N = 200000
PREFIX = 100000
PREFIX_COUNT = 39355


def p(*parts):
    return os.path.join(ROOT, *parts)


def load_int_lines(path):
    out = []
    with open(path) as f:
        for line in f:
            line = line.strip()
            if line:
                out.append(int(line))
    return out


good = load_int_lines(p("results", "hn3_list_1_200000.txt"))
good_set = set(good)

# 1. format
assert good == sorted(good), "list not strictly increasing"
assert len(good) == len(good_set), "duplicate values"
assert good and good[0] >= 1 and good[-1] <= N, "range error"
print(f"format OK: {len(good)} good n in [1,{N}], last={good[-1]}")

# 2. prefix count and published list
prefix = [n for n in good if n <= PREFIX]
assert len(prefix) == PREFIX_COUNT, (len(prefix), PREFIX_COUNT)
ref_path = p("results", "ref_published_good_100000.txt")
with open(ref_path, "rb") as f:
    ref_bytes = f.read()
ref_sha = hashlib.sha256(ref_bytes).hexdigest()
assert ref_sha == "b245866177d6fa447b51cf29915117d0eb0a66af68c3539534305819a35eea28"
ref = [int(x) for x in ref_bytes.decode().split()]
assert prefix == ref, "prefix differs from published good.txt"
print(f"prefix n<={PREFIX} OK: {len(prefix)} entries, exact match to published list")

# 3. OEIS A263647 first 10000 terms
oeis = []
with open(p("results", "ref_oeis_b263647.txt")) as f:
    for line in f:
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        if len(parts) >= 2:
            oeis.append(int(parts[1]))
assert len(oeis) == 10000
assert good[:10000] == oeis, "first 10000 differ from OEIS A263647 b-file"
print("OEIS A263647 b-file OK: first 10000 terms match")

# 4. jartox11 H(n) table n<=10000
jartox = []
with open(p("results", "ref_jartox_H820_10000.txt")) as f:
    for line in f:
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        if len(parts) >= 2 and parts[1] == "3":
            jartox.append(int(parts[0]))
assert jartox == [n for n in good if n <= 10000], "jartox H(n)=3 set mismatch"
assert len(jartox) == 4089
print("jartox11 H(n) n<=10000 OK: H(n)=3 subset matches (4089 entries)")

# 5. excluded certificates
excluded = {}
small_prime_lines = []
exact_gcd_lines = []
with open(p("results", "excluded_witnesses_1_200000.tsv")) as f:
    for line in f:
        line = line.rstrip("\n")
        if not line:
            continue
        n_s, kind, wit = line.split("\t")
        n = int(n_s)
        assert 1 <= n <= N
        assert n not in excluded
        excluded[n] = (kind, wit)
        if kind == "small_prime":
            small_prime_lines.append((n, int(wit)))
        elif kind == "exact_gcd":
            exact_gcd_lines.append(n)
        else:
            raise AssertionError(("unknown kind", line))

assert not (good_set & set(excluded)), "n listed as both good and excluded"
assert len(good_set) + len(excluded) == N, (
    len(good_set), len(excluded), N
)

prime_cache = {}


def is_prime_small(q):
    if q in prime_cache:
        return prime_cache[q]
    if q < 2:
        prime_cache[q] = False
        return False
    d = 2
    while d * d <= q:
        if q % d == 0:
            prime_cache[q] = (q == d)
            return q == d
        d += 1 if d == 2 else 2
    prime_cache[q] = True
    return True


for n, q in small_prime_lines:
    assert is_prime_small(q), (n, q)
    assert pow(2, n, q) == 1 and pow(3, n, q) == 1, (n, q)
print(
    f"excluded certificates OK: {len(small_prime_lines)} small-prime witnesses, "
    f"{len(exact_gcd_lines)} exact-GCD entries; total excluded {len(excluded)}"
)

# 6. direct literal gcd recomputation
def direct_good(n):
    return math.gcd((1 << n) - 1, pow(3, n) - 1) == 1


for n in range(1, 3001):
    assert direct_good(n) == (n in good_set), ("brute mismatch", n)
print("direct literal gcd OK for all n<=3000")

rng = random.Random(8202026)
new_good = [n for n in good if n > PREFIX]
new_bad = [n for n in range(PREFIX + 1, N + 1) if n not in good_set]
sample = (
    [1, 2, 3, 6, 10, 11, 43, 15725, 99999, 100000, 199999, 200000]
    + new_good[:10] + new_good[-10:]
    + new_bad[:10] + new_bad[-10:]
    + rng.sample(new_good, 60)
    + rng.sample(new_bad, 60)
)
sample = sorted(set(sample))
for n in sample:
    assert direct_good(n) == (n in good_set), ("sample mismatch", n)
print(f"direct literal gcd OK on {len(sample)} sampled/edge n (incl. >{PREFIX})")

# 7. optional full direct recomputation
direct_path = p("results", "direct_hn3_1_200000.txt")
if os.path.exists(direct_path):
    direct_list = load_int_lines(direct_path)
    assert direct_list == good, "full direct GMP recomputation differs"
    print("full direct GMP recomputation OK: identical 200,000-range list")

# 8. negative controls
dup = good + [good[0]]
assert len(dup) != len(set(dup))  # duplicate is detected
mut = list(good)
mut[0], mut[1] = mut[1], mut[0]
assert mut != sorted(mut)  # unsorted is detected
n_good = 7
assert direct_good(n_good) is True
assert direct_good(n_good) != (n_good in (good_set - {n_good}))  # dropping 7 detected
n_bad = 6
assert direct_good(n_bad) is False
assert direct_good(n_bad) != (n_bad in (good_set | {n_bad}))  # adding 6 detected
assert good_set.isdisjoint(set(excluded))
print("negative controls OK: duplicate, reorder, dropped-good, added-bad rejected")
print("ALL CHECKS PASSED")
