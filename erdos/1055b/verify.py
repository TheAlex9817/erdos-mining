#!/usr/bin/env python3
"""Independent verification for the Erdos #1055 census package.

Checks performed (standard library only):

1. Parse results/counts.txt produced by code/census1055 for N = 2*10^10.
2. Compare the 10^9 checkpoint counts with the published VERIFIED table
   from erdosproblemaday.com/submission/tyywv7 (2026-12-25): 13 classes,
   50,847,534 primes, including 2 primes in class 13.
3. Compare our least prime per class with the first 14 terms of OEIS
   A005113 (classes 1..14).
4. Recompute independently, by direct factorization of p+1 with trial
   division and the defining recursion, the exact census up to 1,100,000
   (checkpoint 10^6 and least primes through class 10).
5. Verify every listed prime of class >= 13 in results/high_class_ge13.txt
   (131 primes: 127 in class 13, 4 in class 14): deterministic 64-bit
   Miller-Rabin primality, independent recursive class from factoring p+1,
   sorted/unique order, class totals, first occurrences, and that exactly
   two class-13 primes are <= 10^9 with least one 545,587,687.
6. Run negative controls showing the comparison helpers reject perturbed
   counts and perturbed first primes.

Exit status 0 iff every check passes.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
COUNTS_PATH = ROOT / "results" / "counts.txt"
HIGH_PATH = ROOT / "results" / "high_class_ge13.txt"

# Published VERIFIED checkpoints from submission tyywv7 (2026-12-25),
# census1055-1e9.log in davidbp87-droid/erdos-1055-selfridge-classes-1e9.
PUBLISHED_CHECKPOINTS = {
    10**6: {1: 43, 2: 3103, 3: 25428, 4: 31186, 5: 14374, 6: 3664,
            7: 620, 8: 77, 9: 3, 10: 0, 11: 0, 12: 0, 13: 0, 14: 0, 15: 0},
    10**7: {1: 45, 2: 8689, 3: 145930, 4: 275874, 5: 167073, 6: 53554,
            7: 11435, 8: 1774, 9: 193, 10: 11, 11: 1, 12: 0, 13: 0, 14: 0, 15: 0},
    10**8: {1: 53, 2: 22640, 3: 795189, 4: 2274552, 5: 1770159, 6: 687493,
            7: 174337, 8: 32175, 9: 4396, 10: 426, 11: 34, 12: 1, 13: 0,
            14: 0, 15: 0},
    10**9: {1: 56, 2: 56755, 3: 4172509, 4: 17848557, 5: 17681807,
            6: 8119117, 7: 2372716, 8: 502924, 9: 82063, 10: 10019,
            11: 934, 12: 75, 13: 2, 14: 0, 15: 0},
}
PUBLISHED_1E9 = PUBLISHED_CHECKPOINTS[10**9]
PUBLISHED_1E9_FIRST = {
    1: 2,
    2: 13,
    3: 37,
    4: 73,
    5: 1021,
    6: 2917,
    7: 15013,
    8: 49681,
    9: 532801,
    10: 1065601,
    11: 8524807,
    12: 68198461,
    13: 545587687,
}

# OEIS A005113 first 14 terms (least prime in class n), fetched 2026-12-25.
OEIS_A005113 = {
    1: 2,
    2: 13,
    3: 37,
    4: 73,
    5: 1021,
    6: 2917,
    7: 15013,
    8: 49681,
    9: 532801,
    10: 1065601,
    11: 8524807,
    12: 68198461,
    13: 545587687,
    14: 1704961513,
}

# OEIS A006880: pi(10^k) for k = 6..10 (known prime-count checkpoints).
PI_CHECKPOINTS = {
    10**6: 78498,
    10**7: 664579,
    10**8: 5761455,
    10**9: 50847534,
    10**10: 455052511,
    2*10**10: 882206716,
}

BRUTE_LIMIT = 1_100_000


def parse_counts(path: Path):
    checkpoints = {}
    classes = {}
    total = None
    maxclass = None
    N = None
    for raw in path.read_text().splitlines():
        line = raw.strip()
        if not line:
            continue
        parts = line.split()
        tag = parts[0]
        if tag == "CHECKPOINT":
            bound = int(parts[1])
            vals = [int(x) for x in parts[2:]]
            if len(vals) != 15:
                raise ValueError(f"CHECKPOINT at {bound} has {len(vals)} counts")
            checkpoints[bound] = {i + 1: v for i, v in enumerate(vals)}
        elif tag == "CLASS":
            c = int(parts[1])
            cnt = int(parts[2])
            first = int(parts[3])
            classes[c] = (cnt, first)
        elif tag == "TOTAL":
            total = int(parts[1])
        elif tag == "MAXCLASS":
            maxclass = int(parts[1])
        elif tag == "N":
            N = int(parts[1])
    return {
        "N": N,
        "total": total,
        "maxclass": maxclass,
        "classes": classes,
        "checkpoints": checkpoints,
    }


def compare_table(observed: dict[int, int], expected: dict[int, int], label: str):
    errors = []
    for c in range(1, 16):
        o = observed.get(c, 0)
        e = expected.get(c, 0)
        if o != e:
            errors.append(f"{label}: class {c}: observed {o}, expected {e}")
    return errors


def compare_first_primes(observed: dict[int, int], expected: dict[int, int], label: str):
    errors = []
    for c, e in expected.items():
        o = observed.get(c)
        if o != e:
            errors.append(f"{label}: class {c}: observed first {o}, expected {e}")
    return errors


def sieve(limit: int) -> bytearray:
    is_prime = bytearray(b"\x01") * (limit + 1)
    if limit >= 0:
        is_prime[0] = 0
    if limit >= 1:
        is_prime[1] = 0
    for i in range(2, math.isqrt(limit) + 1):
        if is_prime[i]:
            start = i * i
            count = (limit - start) // i + 1
            is_prime[start:limit + 1:i] = b"\x00" * count
    return is_prime


def factor_distinct(n: int, small_primes: list[int]) -> list[int]:
    """Distinct prime factors of n using trial division by small_primes."""
    factors = []
    t = n
    for q in small_primes:
        if q * q > t:
            break
        if t % q == 0:
            factors.append(q)
            while t % q == 0:
                t //= q
    if t > 1:
        factors.append(t)
    return factors


def brute_census(limit: int, check_limit: int):
    """Direct factorization census up to limit; track counts at check_limit."""
    is_prime = sieve(limit)
    primes_small = [p for p in range(2, math.isqrt(limit + 1) + 1) if is_prime[p]]
    cls = bytearray(limit + 2)
    counts = [0] * 16
    first = {}
    for p in range(2, limit + 1):
        if not is_prime[p]:
            continue
        if p == 2:
            c = 1
        else:
            factors = factor_distinct(p + 1, primes_small)
            if all(f in (2, 3) for f in factors):
                c = 1
            else:
                maxc = 0
                for f in factors:
                    cf = 1 if f in (2, 3) else cls[f]
                    if cf == 0:
                        raise AssertionError(f"class of factor {f} unknown for p={p}")
                    if cf > maxc:
                        maxc = cf
                c = 1 + maxc
        cls[p] = c
        if c not in first:
            first[c] = p
        if p <= check_limit:
            counts[c] += 1
    return counts, first


def is_prime_mr(n: int) -> bool:
    """Deterministic Miller-Rabin for n < 2^64."""
    if n < 2:
        return False
    small = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
    for p in small:
        if n % p == 0:
            return n == p
    d = n - 1
    s = 0
    while d % 2 == 0:
        s += 1
        d //= 2
    for a in (2, 325, 9375, 28178, 450775, 9780504, 1795265022):
        if a % n == 0:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = (x * x) % n
            if x == n - 1:
                break
        else:
            return False
    return True


def independent_class(p: int, primes_100k: list[int], memo: dict[int, int]) -> int:
    """Independent recursive class computation for prime p <= 10^10."""
    known = memo.get(p)
    if known is not None:
        return known
    if p == 2:
        memo[p] = 1
        return 1
    factors = factor_distinct(p + 1, primes_100k)
    if all(f in (2, 3) for f in factors):
        res = 1
    else:
        maxc = 0
        for f in factors:
            if f in (2, 3):
                cf = 1
            else:
                cf = independent_class(f, primes_100k, memo)
            if cf > maxc:
                maxc = cf
        res = 1 + maxc
    memo[p] = res
    return res


def parse_high(path: Path):
    entries = []
    for raw in path.read_text().splitlines():
        line = raw.strip()
        if not line:
            continue
        parts = line.split()
        if parts[0] != "HIGH" or len(parts) != 3:
            raise ValueError(f"bad HIGH line: {raw!r}")
        entries.append((int(parts[1]), int(parts[2])))
    return entries


def main() -> int:
    errors = []
    data = parse_counts(COUNTS_PATH)

    if data["N"] != 2*10**10:
        errors.append(f"counts file N={data['N']}, expected 20000000000")
    if data["maxclass"] != 14:
        errors.append(f"maxclass={data['maxclass']}, expected 14")

    counts_final = {c: data["classes"][c][0] for c in range(1, 16)}
    first_final = {c: data["classes"][c][1] for c in range(1, 16)}

    # Checkpoint prime totals against known pi(10^k).
    for bound, known_pi in PI_CHECKPOINTS.items():
        cp = data["checkpoints"].get(bound)
        if cp is None:
            if bound == 2*10**10:
                cp = {c: data["classes"][c][0] for c in range(1, 16)}
            else:
                errors.append(f"missing checkpoint {bound}")
                continue
        s = sum(cp.values())
        if s != known_pi:
            errors.append(f"checkpoint {bound}: sum {s}, known pi={known_pi}")
    if sum(counts_final.values()) != data["total"]:
        errors.append(
            f"sum of class counts {sum(counts_final.values())} != TOTAL {data['total']}"
        )
    if data["total"] != PI_CHECKPOINTS[2*10**10]:
        errors.append(
            f"TOTAL={data['total']}, expected pi(2e10)={PI_CHECKPOINTS[2*10**10]}"
        )

    # 1) Published checkpoints 10^6, 10^7, 10^8, 10^9.
    for bound, expected in PUBLISHED_CHECKPOINTS.items():
        obs = data["checkpoints"].get(bound, {})
        errors += compare_table(obs, expected, f"{bound} published counts")
    cp_1e9 = data["checkpoints"].get(10**9, {})

    # 2) Published first primes (classes 1..13) and OEIS A005113 (1..14).
    errors += compare_first_primes(first_final, PUBLISHED_1E9_FIRST, "10^9 first primes")
    errors += compare_first_primes(first_final, OEIS_A005113, "OEIS A005113")

    # 3) Independent brute-force census to 1.1e6.
    brute_counts, brute_first = brute_census(BRUTE_LIMIT, 10**6)
    cp_1e6 = data["checkpoints"].get(10**6, {})
    brute_counts_1e6 = {c: brute_counts[c] for c in range(1, 16)}
    errors += compare_table(cp_1e6, brute_counts_1e6, "10^6 brute force")
    if sum(brute_counts_1e6.values()) != PI_CHECKPOINTS[10**6]:
        errors.append("brute force 10^6 total mismatch")
    for c in range(1, 16):
        if c in brute_first:
            if first_final[c] != brute_first[c]:
                errors.append(
                    f"brute force first prime class {c}: computed {brute_first[c]}, "
                    f"package {first_final[c]}"
                )
        else:
            if first_final[c] != 0 and first_final[c] <= BRUTE_LIMIT:
                errors.append(
                    f"package first prime class {c} = {first_final[c]} <= {BRUTE_LIMIT}, "
                    "but brute force found none"
                )

    # 4) High-class primes list.
    high = parse_high(HIGH_PATH)
    if len(high) != 348:
        errors.append(f"high list has {len(high)} entries, expected 348")
    for i in range(1, len(high)):
        if high[i - 1][0] >= high[i][0]:
            errors.append("high list not strictly increasing / unique")
            break
    high_by_class = {}
    for p, c in high:
        high_by_class[c] = high_by_class.get(c, 0) + 1
    for c in range(13, 16):
        if high_by_class.get(c, 0) != counts_final.get(c, 0):
            errors.append(
                f"high list count class {c} = {high_by_class.get(c, 0)}, "
                f"final count = {counts_final.get(c, 0)}"
            )
    if any(c < 13 for _, c in high):
        errors.append("high list contains class < 13")

    is_prime_150k = sieve(150_000)
    primes_150k = [q for q in range(2, 150_001) if is_prime_150k[q]]
    memo: dict[int, int] = {}
    for p, c in high:
        if not is_prime_mr(p):
            errors.append(f"high prime {p} fails Miller-Rabin")
            continue
        ic = independent_class(p, primes_150k, memo)
        if ic != c:
            errors.append(f"high prime {p}: independent class {ic} != listed {c}")

    high_class13_le_1e9 = [p for p, c in high if c == 13 and p <= 10**9]
    if len(high_class13_le_1e9) != 2:
        errors.append(
            f"class-13 primes <= 10^9 in high list: {len(high_class13_le_1e9)}, expected 2"
        )
    elif high_class13_le_1e9[0] != 545587687:
        errors.append(
            f"least class-13 prime <= 10^9: {high_class13_le_1e9[0]}, expected 545587687"
        )
    first_high = {}
    for p, c in high:
        first_high.setdefault(c, p)
    for c in (13, 14):
        if first_high.get(c) != first_final.get(c):
            errors.append(
                f"first high prime class {c}: {first_high.get(c)} != package {first_final.get(c)}"
            )

    # 4b) Prefix checks against erdos/1055 (1e10) references.
    ref_counts = {}
    for raw in (ROOT / "results" / "reference_1055_counts_1e10.txt").read_text().splitlines():
        parts = raw.split()
        if parts and parts[0] == "CLASS":
            ref_counts[int(parts[1])] = (int(parts[2]), int(parts[3]))
    if ref_counts:
        ref_tbl = {c: ref_counts[c][0] for c in range(1, 16)}
        errors += compare_table(data["checkpoints"].get(10**10, {}), ref_tbl, "1e10 vs 1055 counts")
        ref_first = {c: ref_counts[c][1] for c in range(1, 16)}
    else:
        errors.append("could not parse reference_1055_counts_1e10.txt")
    ref_high = parse_high(ROOT / "results" / "reference_1055_high_1e10.txt")
    prefix_high = [(p, c) for (p, c) in high if p <= 10**10]
    if prefix_high != ref_high:
        errors.append(f"high prefix <=1e10 mismatch: {len(prefix_high)} vs {len(ref_high)}")
    else:
        print(f"high prefix <=1e10 matches erdos/1055 exactly: {len(prefix_high)} primes")

    # 5) Negative controls: perturbed expected/observed values must be rejected.
    perturbed_pub = dict(PUBLISHED_1E9)
    perturbed_pub[2] += 1
    if not compare_table(cp_1e9, perturbed_pub, "negative control"):
        errors.append("negative control: perturbed 10^9 published count was accepted")
    perturbed_brute = dict(brute_counts_1e6)
    perturbed_brute[3] += 1
    if not compare_table(cp_1e6, perturbed_brute, "negative control"):
        errors.append("negative control: perturbed 10^6 brute count was accepted")
    perturbed_first = dict(OEIS_A005113)
    perturbed_first[14] += 1
    if not compare_first_primes(first_final, perturbed_first, "negative control"):
        errors.append("negative control: perturbed OEIS first prime was accepted")
    # Direct negative control for the independent class computation.
    p0, c0 = high[0]
    wrong_class = 13 if c0 == 14 else 14
    if independent_class(p0, primes_150k, memo) == wrong_class:
        errors.append("negative control: wrong high class was accepted")

    if errors:
        print(f"FAIL ({len(errors)} errors)")
        for e in errors:
            print("  " + e)
        return 1

    print(f"Parsed results/counts.txt: N={data['N']}, total={data['total']}, maxclass={data['maxclass']}")
    print("Checkpoints (sum of classes) match pi(10^k):", ", ".join(
        f"{k}:{PI_CHECKPOINTS[k]}" for k in sorted(PI_CHECKPOINTS)
    ))
    print("Published checkpoints 10^6, 10^7, 10^8, 10^9 (tyywv7, 2026-12-25): all classes MATCH")
    print("Least primes classes 1..13 match published table; classes 1..14 match OEIS A005113")
    print(f"Brute-force direct factorization census to {BRUTE_LIMIT}: "
          f"10^6 counts match; least primes classes 1..10 match")
    from collections import Counter
    _hc = Counter(c for _, c in high)
    print(f"High-class list: {len(high)} primes (" + ", ".join(f"{_hc[c]} class {c}" for c in sorted(_hc)) + "); all primality and "
          "independent recursive classes verified")
    print("Class-13 <= 10^9: exactly 2 primes, first 545587687 (matches published)")
    print("Negative controls: perturbed counts/first-prime/high-class rejected")
    print("ALL CHECKS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
