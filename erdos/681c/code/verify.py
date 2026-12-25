#!/usr/bin/env python3
"""Independent verification for the Erdos #681 census to 3*10^8 (681c)."""
import json, math, random, sys, os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def is_prime(n):
    if n < 2: return False
    if n % 2 == 0: return n == 2
    r = math.isqrt(n)
    i = 3
    while i <= r:
        if n % i == 0: return False
        i += 2
    return True

def lpf(n):
    if n % 2 == 0: return 2
    r = math.isqrt(n)
    i = 3
    while i <= r:
        if n % i == 0: return i
        i += 2
    return n

def min_k(n):
    """Return least k>=1 with n+k composite and lpf(n+k) > k^2, else None."""
    if not is_prime(n + 1):
        return 1
    k = 2
    while k * k * k * k < n + k:
        mm = n + k
        if not is_prime(mm) and lpf(mm) > k * k:
            return k
        k += 1
    return None

def main():
    summary = json.load(open(os.path.join(BASE, "results", "scan_3e8_summary.json")))
    exc = json.load(open(os.path.join(BASE, "results", "exceptions_3e8.json")))
    ref_sum = json.load(open(os.path.join(BASE, "results", "reference_2e8_summary.json")))
    ref_exc = json.load(open(os.path.join(BASE, "results", "reference_2e8_exceptions.json")))
    N = summary["N"]
    errs = 0
    def chk(cond, msg):
        nonlocal errs
        if not cond:
            errs += 1
            print("FAIL:", msg)

    chk(N == 300_000_000, "N")
    chk(summary["checked_n"] + summary["num_exceptions"] == N, "checked+exc")
    chk(len(exc) == summary["num_exceptions"], "len(exc)==num_exceptions")
    chk(all(exc[i] < exc[i+1] for i in range(len(exc)-1)), "exc sorted unique")
    chk(exc[-1] == summary["last_exception"] == summary["max_exception"], "last/max exc")
    print("N", N, "checked", summary["checked_n"], "exceptions", len(exc),
          "last_exc", exc[-1], "max_minimal_k", summary["max_minimal_k"])

    # Prefix equals the 10^8 reference exactly
    pre = [x for x in exc if x <= 200_000_000]
    chk(pre == ref_exc, "prefix 1..2e8 exceptions mismatch: %d vs %d" % (len(pre), len(ref_exc)))
    print("prefix <=2e8 exceptions match reference:", len(pre))

    # Checkpoint consistency for exception counts
    cps = summary["checkpoints"]
    for key, cp in cps.items():
        n = int(key)
        cnt = sum(1 for x in exc if x <= n)
        chk(cnt == cp["exceptions_so_far"], f"checkpoint {n} exception count")
        le = max((x for x in exc if x <= n), default=None)
        chk(le == cp["last_exc_so_far"], f"checkpoint {n} last_exc")
    print("checkpoints checked:", len(cps), "exception counts and last exceptions match")

    # overlap checkpoints vs 2e8 reference
    for key, cp in ref_sum["checkpoints"].items():
        if key in cps:
            chk(cps[key]["exceptions_so_far"] == cp["exceptions_so_far"], f"overlap checkpoint {key}")

    # Distribution sums to checked_n and max matches
    dist = {int(k): v for k, v in summary["distribution_minimal_k"].items()}
    chk(sum(dist.values()) == summary["checked_n"], "distribution sum")
    chk(max(dist) == summary["max_minimal_k"], "distribution max")
    print("distribution sum", sum(dist.values()), "max k", max(dist))

    # Verify max-minimal-k witness with minimality
    nmax = summary["max_minimal_k_n"]
    kmax = summary["max_minimal_k"]
    chk(nmax + kmax == summary["max_minimal_k_m"], "maxk m")
    got = min_k(nmax)
    chk(got == kmax, f"min_k at maxk n: got {got} expected {kmax}")
    chk(not is_prime(nmax + kmax) and lpf(nmax + kmax) > kmax * kmax, "maxk witness")
    print("max minimal k verified at n=%d: k=%d" % (nmax, kmax))

    # Independent samples: new exceptions and random n in (1e8, 2e8]
    rng = random.Random(6812027)
    exc_set = set(exc)
    new_exc = [x for x in exc if x > 200_000_000]
    sample_exc = rng.sample(new_exc, 60)
    bad_exc = [n for n in sample_exc if min_k(n) is not None]
    chk(not bad_exc, f"sample exceptions false positives: {bad_exc[:5]}")
    print("sample new exceptions no-witness confirmed:", len(sample_exc))
    sample_n = [rng.randrange(200_000_001, N + 1) for _ in range(150)]
    mism = 0
    for n in sample_n:
        k = min_k(n)
        pred = (k is not None)
        actual = (n not in exc_set)
        if pred != actual:
            mism += 1
            if mism <= 5: print("MISMATCH n", n, "k", k, "in_exc", n in exc_set)
    chk(mism == 0, f"sample random mismatches {mism}")
    print("random samples in (2e8,3e8] checked:", len(sample_n), "mismatches", mism)

    # Positive control: n=3 has n+1=4 composite, so k=1 works.
    # n=1 (2 prime, 3 prime) is an exception.
    chk(min_k(3) == 1, "min_k(3)")
    chk(min_k(1) is None, "min_k(1)")
    print("positive controls: min_k(3)=1, min_k(1)=None")

    if errs == 0:
        print("ALL CHECKS PASSED")
        return 0
    print("CHECKS FAILED:", errs)
    return 1

if __name__ == "__main__":
    sys.exit(main())
