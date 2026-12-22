#!/usr/bin/env python3
"""Adversarial verification of the #699 sweep (search699.py, README.md).

V1  decide() vs full factorization on random small triples.
V2  filtered sweep == brute-force sweep (J = 20, variants ge and gt).
V3  positive controls: (28,5,14) for p > i; (10,6,7) for the literal
    domain i < j <= n (shows the n/2 hypothesis is essential).
V4  random non-counterexamples: exhibit an explicit prime p >= i | g.
V5  full certificate check of every counterexample the control sweep finds.

Exit code 0 iff every check passes.
"""
import os
import random
import sys
from math import comb, gcd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from search699 import decide, primes_up_to, strip_small, sweep  # noqa: E402


def is_prime(n):
    """Deterministic for n < 3.3e24 (first 12 prime bases); above that a
    strong probable-prime test.  Used only for samples, never to declare a
    counterexample (whose prime factors are all small)."""
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def pollard_rho(n):
    if n % 2 == 0:
        return 2
    for c in range(1, 100):
        x = y = 2
        d = 1
        while d == 1:
            x = (x * x + c) % n
            y = (y * y + c) % n
            y = (y * y + c) % n
            d = gcd(abs(x - y), n)
        if d != n:
            return d
    raise RuntimeError("rho failed")


def factor(n, out=None):
    if out is None:
        out = {}
    if n == 1:
        return out
    if is_prime(n):
        out[n] = out.get(n, 0) + 1
        return out
    d = pollard_rho(n)
    factor(d, out)
    factor(n // d, out)
    return out


def reference_cex(n, i, j, variant):
    """Independent decision via complete factorization of the gcd."""
    g = gcd(comb(n, i), comb(n, j))
    if g == 1:
        return True, 1
    big = max(factor(g))
    return (big < i if variant == "ge" else big <= i), big


def v1(rng):
    bad = 0
    for _ in range(300):
        n = rng.randint(4, 200)
        j = rng.randint(2, n // 2)
        i = rng.randint(1, j - 1)
        for variant in ("ge", "gt"):
            g, rem, got = decide(n, i, j, variant)
            want, big = reference_cex(n, i, j, variant)
            if got != want:
                bad += 1
                print("  V1 MISMATCH", (n, i, j, variant), "got", got,
                      "want", want, "max prime", big)
    print("V1 decide vs full factorization: 300 random triples x 2 variants,",
          bad, "mismatches")
    return bad == 0


def v2():
    ok = True
    for variant in ("ge", "gt"):
        a = sweep(20, variant=variant, use_filters=True)
        b = sweep(20, variant=variant, use_filters=False)
        ca = sorted((c["n"], c["i"], c["j"]) for c in a["counterexamples"])
        cb = sorted((c["n"], c["i"], c["j"]) for c in b["counterexamples"])
        print("V2", variant, ": filtered", len(ca), "vs brute force", len(cb),
              "counterexamples")
        ok = ok and ca == cb
        if variant == "gt":
            ok = ok and len(ca) > 0  # the test must not be vacuous
    return ok


def v3():
    ok = True
    gt = sweep(20, variant="gt")
    found = {(c["n"], c["i"], c["j"]): int(c["g"]) for c in gt["counterexamples"]}
    ok = ok and (28, 5, 14) in found and found[(28, 5, 14)] == 1080
    print("V3 p>i control (28,5,14): found", (28, 5, 14) in found,
          "g =", found.get((28, 5, 14)), "(page: 2^3*3^3*5 = 1080)")
    first = None
    for n in range(4, 31):
        for j in range(2, n + 1):
            for i in range(1, j):
                if decide(n, i, j, "ge")[2]:
                    first = (n, i, j)
                    break
            if first:
                break
        if first:
            break
    g = gcd(comb(10, 6), comb(10, 7))
    ok = ok and first == (4, 1, 4) and g == 30 and max(factor(g)) == 5 < 6
    print("V3 literal domain i<j<=n: smallest counterexample", first,
          "| (10,6,7): g =", g, "= 2*3*5, largest prime 5 < i = 6")
    return ok


def v4(rng):
    ok = True
    witnesses = 0
    attempts = 0
    small_primes = primes_up_to(100000)
    while witnesses < 50 and attempts < 5000:
        attempts += 1
        n = rng.randint(10, 600)
        j = rng.randint(2, n // 2)
        i = rng.randint(2, j - 1)
        g, rem, cex = decide(n, i, j, "ge")
        if cex:
            continue
        # rem > 1 has only prime factors >= i: find one by trial division
        p = None
        for q in small_primes:
            if q >= i and rem % q == 0:
                p = q
                break
        if p is None:
            continue
        witnesses += 1
        if not (is_prime(p) and p >= i and g % p == 0
                and comb(n, i) % p == 0 and comb(n, j) % p == 0):
            ok = False
            print("  V4 BAD WITNESS", (n, i, j), p)
    print("V4 explicit witness primes for random non-counterexamples:",
          witnesses, "found in", attempts, "attempts")
    return ok and witnesses >= 50


def v5():
    ok = True
    for variant in ("ge", "gt"):
        res = sweep(20, variant=variant)
        for c in res["counterexamples"]:
            n, i, j, g = c["n"], c["i"], c["j"], int(c["g"])
            fac = factor(g)
            prod = 1
            for p, e in fac.items():
                assert is_prime(p)
                prod *= p ** e
            big = max(fac)
            good = (prod == g == gcd(comb(n, i), comb(n, j))
                    and (big < i if variant == "ge" else big <= i))
            ok = ok and good
            print("V5 certificate", variant, (n, i, j), "g =", g, "=",
                  " * ".join(f"{p}^{e}" for p, e in sorted(fac.items())),
                  "max prime", big, "OK" if good else "BAD")
    return ok


def main():
    rng = random.Random(20261222)
    results = [("V1", v1(rng)), ("V2", v2()), ("V3", v3()),
               ("V4", v4(rng)), ("V5", v5())]
    print()
    for name, ok in results:
        print(name, "PASS" if ok else "FAIL")
    return 0 if all(ok for _, ok in results) else 1

def v6(J=16):
    """Exhaustive audit: for every triple with j <= J fully factor the gcd
    and check the counterexample predicate against the factorization."""
    seen = 0
    for j in range(2, J + 1):
        for n in range(2 * j, j * j + 1):
            for i in range(1, j):
                g = gcd(comb(n, i), comb(n, j))
                seen += 1
                if g == 1:
                    print("  V6 COUNTEREXAMPLE (g = 1)", n, i, j)
                    return False
                fac = factor(g)
                if max(fac) < i:
                    print("  V6 COUNTEREXAMPLE", n, i, j, g, fac)
                    return False
    print("V6 exhaustive full-factorization audit, j <=", J, ":", seen,
          "triples, every gcd factored, no counterexample")
    return True


def main():
    rng = random.Random(20261222)
    results = [("V1", v1(rng)), ("V2", v2()), ("V3", v3()),
               ("V4", v4(rng)), ("V5", v5()), ("V6", v6())]
    print()
    for name, ok in results:
        print(name, "PASS" if ok else "FAIL")
    return 0 if all(ok for _, ok in results) else 1

def v6(J=16):
    """Exhaustive audit: for every triple with j <= J fully factor the gcd
    and check the counterexample predicate against the factorization."""
    seen = 0
    for j in range(2, J + 1):
        for n in range(2 * j, j * j + 1):
            for i in range(1, j):
                g = gcd(comb(n, i), comb(n, j))
                seen += 1
                if g == 1:
                    print("  V6 COUNTEREXAMPLE (g = 1)", n, i, j)
                    return False
                fac = factor(g)
                if max(fac) < i:
                    print("  V6 COUNTEREXAMPLE", n, i, j, g, fac)
                    return False
    print("V6 exhaustive full-factorization audit, j <=", J, ":", seen,
          "triples, every gcd factored, no counterexample")
    return True


def main():
    rng = random.Random(20261222)
    results = [("V1", v1(rng)), ("V2", v2()), ("V3", v3()),
               ("V4", v4(rng)), ("V5", v5()), ("V6", v6())]
    print()
    for name, ok in results:
        print(name, "PASS" if ok else "FAIL")
    return 0 if all(ok for _, ok in results) else 1


if __name__ == "__main__":
    sys.exit(main())
