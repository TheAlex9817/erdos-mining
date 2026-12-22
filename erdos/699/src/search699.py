#!/usr/bin/env python3
"""Exact sweep for Erdos-Szekeres problem #699 (the p >= i statement).

Statement (erdosproblems.com/699):
  for every 1 <= i < j <= n/2 there is a prime p >= i with
  p | gcd(C(n,i), C(n,j)).

A triple (n,i,j) is a COUNTEREXAMPLE iff every prime factor of
g = gcd(C(n,i), C(n,j)) is < i.

Exact decision, without factoring g: remove every prime p < i from g by
exact division.  The remainder is 1 iff (n,i,j) is a counterexample:
a remainder > 1 has only prime factors >= i, and each of them divides g.

Lemmas that make the sweep finite and small (proofs in README.md):
  (Z) i = 1 is never a counterexample: n/gcd(n,j) divides gcd(n,C(n,j))
      and n/gcd(n,j) >= n/j >= 2.
  (P) If p is prime and n-i < p <= n then p divides both C(n,i) and
      C(n,j) (p > n-i >= n/2 >= j > i).  So i <= n - prevprime(n).
  (S) If p > j is prime then p | C(n,i) iff n mod p < i.  So for i >= 2
      every prime p > j needs n mod p >= 2, i.e. n(n-1) has no prime
      factor > j.  If lpf(n-r) > j for some r < i then i and every
      larger i are killed.
  (B) n <= j^2 (literature bound; re-derived conditionally in
      check_bound.py, see README).

Usage:
  python3 search699.py --J 1000
  python3 search699.py --J 1000 --variant gt     # p > i refinement
  python3 search699.py --J 1000 --mult 2         # robustness: n <= 2j^2
  python3 search699.py --J 20 --no-filters       # brute-force cross-check
"""
import argparse
import hashlib
import json
import sys
import time
from math import comb, gcd, isqrt


def primes_up_to(n):
    """Primes <= n by a bytearray sieve of Eratosthenes."""
    if n < 2:
        return []
    sieve = bytearray(b"\x01") * (n + 1)
    sieve[0:2] = b"\x00\x00"
    for p in range(2, isqrt(n) + 1):
        if sieve[p]:
            start = p * p
            sieve[start::p] = b"\x00" * (((n - start) // p) + 1)
    return [k for k in range(2, n + 1) if sieve[k]]


def prev_prime_array(N, primes):
    """prev[m] = largest prime <= m (0 if none), for 0 <= m <= N."""
    prev = [0] * (N + 1)
    idx = 0
    last = 0
    for m in range(N + 1):
        if idx < len(primes) and primes[idx] == m:
            last = m
            idx += 1
        prev[m] = last
    return prev


def largest_prime_factor_array(N, primes):
    """lpf[m] = largest prime factor of m, for 1 <= m <= N (1 for m = 1)."""
    lpf = [1] * (N + 1)
    for p in primes:
        if p > N:
            break
        for m in range(p, N + 1, p):
            lpf[m] = p
    return lpf


def ceil_sqrt(x):
    r = isqrt(x)
    return r if r * r == x else r + 1


def strip_small(g, small):
    """Remove every prime in `small` from g by exact division."""
    for p in small:
        while g % p == 0:
            g //= p
    return g


def decide(n, i, j, variant="ge"):
    """Exact decision for one triple: (g, remainder, is_counterexample).

    variant "ge" is the problem (need a prime p >= i);
    variant "gt" is the p > i refinement (need a prime p > i).
    """
    g = gcd(comb(n, i), comb(n, j))
    small = [p for p in primes_up_to(i) if (p < i if variant == "ge" else p <= i)]
    rem = strip_small(g, small)
    return g, rem, rem == 1


def sweep(J, mult=1, variant="ge", use_filters=True):
    """Exact sweep of all (n,i,j): 2 <= i < j <= n/2, j <= J, n <= mult*j^2.

    Returns a summary dict; rows[j] counts the classification per j.
    Every i in 2..j-1 is classified exactly once as
    checked / pruned_P / pruned_S / pruned_I.
    """
    t0 = time.perf_counter()
    Nmax = J * J * mult
    primes = primes_up_to(Nmax + 1)
    prev = prev_prime_array(Nmax, primes)
    lpf = largest_prime_factor_array(Nmax, primes) if use_filters else None
    small_for = [
        tuple(p for p in primes if (p < i if variant == "ge" else p <= i))
        for i in range(J + 2)
    ]
    rows = [
        dict(j=j, n_lo=2 * j, n_hi=j * j * mult, triples=0, checked=0,
             pruned_P=0, pruned_S=0, pruned_I=0, cex=0)
        for j in range(J + 1)
    ]
    cex = []
    for n in range(4, Nmax + 1):
        h = n - prev[n]
        jlo = max(2, ceil_sqrt((n + mult - 1) // mult))
        jhi = min(J, n // 2)
        if jlo > jhi:
            continue
        if use_filters:
            t = max(lpf[n], lpf[n - 1])
            j0 = max(jlo, t)
        else:
            j0 = jlo
        for j in range(jlo, min(j0, jhi + 1)):
            row = rows[j]
            row["triples"] += j - 2
            if h < 1:
                row["pruned_P"] += j - 2
            else:
                row["pruned_S"] += j - 2
        if j0 > jhi:
            continue
        M = comb(n, j0)
        for j in range(j0, jhi + 1):
            row = rows[j]
            row["triples"] += j - 2
            if j > j0:
                M = M * (n - j + 1) // j
            if h < 1:
                row["pruned_P"] += j - 2
                continue
            imax = min(j - 1, h) if use_filters else j - 1
            if imax < 2:
                row["pruned_P"] += j - 2
                continue
            if use_filters:
                r = 2
                while r <= imax and lpf[n - r] <= j:
                    r += 1
                hi_i = min(imax, r)
            else:
                hi_i = imax
            row["checked"] += hi_i - 1
            row["pruned_I"] += imax - hi_i
            row["pruned_P"] += (j - 1) - imax
            c = n * (n - 1) // 2
            for i in range(2, hi_i + 1):
                if i > 2:
                    c = c * (n - i + 1) // i
                g = gcd(c, M)
                if strip_small(g, small_for[i]) == 1:
                    row["cex"] += 1
                    cex.append(dict(n=n, i=i, j=j, g=g))
    elapsed = time.perf_counter() - t0
    keys = ("triples", "checked", "pruned_P", "pruned_S", "pruned_I", "cex")
    tot = {k: sum(r[k] for r in rows) for k in keys}
    assert tot["triples"] == (tot["checked"] + tot["pruned_P"]
                              + tot["pruned_S"] + tot["pruned_I"]), tot
    assert tot["cex"] <= tot["checked"]
    assert all(c["i"] >= 2 and c["j"] > c["i"] and 2 * c["j"] <= c["n"] for c in cex)
    digest = hashlib.sha256(
        json.dumps([rows[j] for j in range(2, J + 1)], sort_keys=True).encode()
    ).hexdigest()
    return dict(
        J=J, mult=mult, variant=variant, filters=use_filters, n_max=Nmax,
        triples_total=tot["triples"], checked=tot["checked"],
        pruned_P=tot["pruned_P"], pruned_S=tot["pruned_S"],
        pruned_I=tot["pruned_I"], counterexample_count=tot["cex"],
        counterexamples=[dict(n=c["n"], i=c["i"], j=c["j"], g=str(c["g"]))
                         for c in cex],
        elapsed_s=round(elapsed, 3), rows_digest_sha256=digest,
        rows=rows[2:],
    )


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--J", type=int, default=100, help="max j (default 100)")
    ap.add_argument("--mult", type=int, default=1,
                    help="n <= mult*j^2 (default 1 = literature bound)")
    ap.add_argument("--variant", choices=["ge", "gt"], default="ge",
                    help="ge: p >= i (the problem); gt: p > i (control)")
    ap.add_argument("--no-filters", action="store_true",
                    help="disable lemmas P/S/I (brute force, cross-checks)")
    ap.add_argument("--rows", action="store_true",
                    help="include the per-j table in the JSON output")
    args = ap.parse_args(argv)
    summary = sweep(args.J, args.mult, args.variant, not args.no_filters)
    if not args.rows:
        summary.pop("rows")
    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
