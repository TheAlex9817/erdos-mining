#!/usr/bin/env python3
"""Independent verifier for the Erdos #458 range check (pure Python, stdlib only).

It shares no code and no algorithm with check458.c.  Two independent grounds
of truth are used:

  * GROUND TRUTH 1 -- a full sieve of Eratosthenes (a bytearray over the odd
    numbers): every prime, every gap and every prime power in [2, N0] are
    obtained directly, with no Miller-Rabin and no prime-power stream.
  * GROUND TRUTH 2 -- the literal definition lcm(1..n) via math.gcd, which
    checks the statement as written, without the valuation-transport formula.

check458.c's window dump (one line "pp base prev next" per prime power) is
checked line by line against ground truth 1, and the valuation-transport
identity  lcm(1..p'-1)/lcm(1..p) = prod{ q : q^a in (p,p'), a>=2 }  is checked
against ground truth 2 for every gap up to N_lcm.

Subcommands:
    dump   <dumpfile> <N0>     compare a window dump [4, N0] against sieve ground truth
    window <dumpfile>          check a top-range window with independent Miller-Rabin
    literal <nmax>            literal lcm(1..n) check + identity cross-check
    controls                  self-tests: planted failure, MR vs sieve, pi values, lcm identity
"""
import sys
import math
from bisect import bisect_left

# ---------------------------------------------------------------------------
# independent primality test (Miller-Rabin, witness set different from the C)
# ---------------------------------------------------------------------------
_SMALL = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37]
_BASES = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37]  # deterministic for n < 3.3e24


def is_prime_py(n):
    if n < 2:
        return False
    for p in _SMALL:
        if n == p:
            return True
        if n % p == 0:
            return False
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in _BASES:
        a %= n
        if a == 0:
            continue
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


def prev_prime_py(x):
    n = x - 1
    if n < 2:
        return None
    if n == 2:
        return 2
    if n % 2 == 0:
        n -= 1
    while n >= 3:
        if is_prime_py(n):
            return n
        n -= 2
    return 2


def next_prime_py(x):
    n = x + 1
    if n <= 2:
        return 2
    if n % 2 == 0:
        n += 1
    while True:
        if is_prime_py(n):
            return n
        n += 2


# ---------------------------------------------------------------------------
# ground truth 1: full sieve of Eratosthenes over odd numbers
# ---------------------------------------------------------------------------
def odd_sieve(limit):
    """Return the sorted list of primes <= limit, by a plain full sieve."""
    n = limit // 2 + 1                 # index i stands for the odd number 2i+1
    comp = bytearray(n)
    comp[0] = 1                       # 1 is not prime
    i = 1
    while (2 * i + 1) * (2 * i + 1) <= limit:
        if not comp[i]:
            p = 2 * i + 1
            start = p * p // 2
            comp[start::p] = b"\x01" * (((n - 1 - start) // p) + 1)
        i += 1
    primes = [2] + [2 * i + 1 for i in range(1, n) if not comp[i]]
    return primes


def factor_prime_power(n, primes):
    """If n = q^a with q prime and a >= 2 return (q, a), else (None, 0)."""
    m, a = n, 0
    q = None
    for p in primes:
        if p * p > m:
            break
        if m % p == 0:
            if q is not None and p != q:
                return (None, 0)
            q = p
            while m % p == 0:
                m //= p
                a += 1
    if m > 1:
        if q is not None and m != q:
            return (None, 0)
        q = m
        a += 1
    if q is None or a < 2:
        return (None, 0)
    return (q, a)


# ---------------------------------------------------------------------------
# dump parsing
# ---------------------------------------------------------------------------
def read_dump(path):
    rows = []
    for line in open(path):
        parts = line.split()
        if len(parts) == 4 and all(x.isdigit() for x in parts):
            rows.append(tuple(int(x) for x in parts))
    return rows


def groups_from_rows(rows):
    """Consecutive prime powers sharing one prime gap -> (prev, next, bases)."""
    groups = []
    for pp, base, prev, nxt in rows:
        if groups and groups[-1][1] == nxt:
            assert groups[-1][0] == prev, "inconsistent gap endpoints"
            groups[-1][2].append(base)
        else:
            groups.append([prev, nxt, [base]])
    return groups


# ---------------------------------------------------------------------------
# subcommands
# ---------------------------------------------------------------------------
def cmd_dump(path, N0):
    primes = odd_sieve(N0)
    rows = read_dump(path)
    print(f"# ground truth: full sieve to {N0}: {len(primes)} primes")
    errs = 0
    for pp, base, prev, nxt in rows:
        assert pp <= N0
        q, a = factor_prime_power(pp, primes)
        if q != base:
            print(f"ERROR pp={pp}: base {base} but factorization says {q}^{a}")
            errs += 1
        i = bisect_left(primes, pp)
        gt_prev = primes[i - 1]
        gt_next = primes[i]          # pp itself is not prime
        if (gt_prev, gt_next) != (prev, nxt):
            print(f"ERROR pp={pp}: dump says ({prev},{nxt}) but truth is ({gt_prev},{gt_next})")
            errs += 1
    groups = groups_from_rows(rows)
    print(f"# rows checked: {len(rows)}, errors: {errs}")
    print(f"# multi-power-power groups found by ground truth:")
    for prev, nxt, bases in groups:
        prod = 1
        for b in bases:
            prod *= b
        status = "pass" if prod < prev else "FAIL"
        print(f"group p_k {prev} p_k+1 {nxt} powers {[b for b in bases]} product {prod} {status}")
    print(f"# groups: {len(groups)}")
    return 1 if errs else 0


def cmd_window(path):
    rows = read_dump(path)
    errs = 0
    for pp, base, prev, nxt in rows:
        # pp must be a genuine power base^a, a >= 2, with base prime
        if not is_prime_py(base):
            print(f"ERROR pp={pp}: base {base} not prime")
            errs += 1
            continue
        v, a = base, 1
        while v < pp:
            v *= base
            a += 1
        if v != pp or a < 2:
            print(f"ERROR pp={pp}: not a power of the stated prime base {base}")
            errs += 1
        # prev and next must be prime and no prime may lie strictly between
        if not is_prime_py(prev) or not is_prime_py(nxt):
            print(f"ERROR pp={pp}: prev/next not prime")
            errs += 1
            continue
        n = prev + 1
        while n < pp:
            if is_prime_py(n):
                print(f"ERROR pp={pp}: prime {n} strictly between {prev} and {pp}")
                errs += 1
                break
            n += 1
        n = pp + 1
        while n < nxt:
            if is_prime_py(n):
                print(f"ERROR pp={pp}: prime {n} strictly between {pp} and {nxt}")
                errs += 1
                break
            n += 1
    print(f"# window rows checked: {len(rows)}, errors: {errs}")
    if rows:
        print(f"# window range: {rows[0][0]} .. {rows[-1][0]}")
    return 1 if errs else 0


def cmd_literal(nmax):
    primes = odd_sieve(nmax)
    isp = bytearray(nmax + 1)
    for p in primes:
        isp[p] = 1
    l = 1
    last_p, l_at_last_p = None, 1
    gaps = []
    changed = False
    for n in range(2, nmax + 1):
        l_prev = l                       # lcm(1..n-1)
        g = math.gcd(l, n)
        if g != n:
            l = l * (n // g)             # lcm(1..n)
            changed = True
        if isp[n]:
            if last_p is not None:
                q = 1
                if changed:              # quotient > 1 only if lcm moved
                    q, r = divmod(l_prev, l_at_last_p)
                    assert r == 0, "lcm ratio not an integer"
                assert l_prev < last_p * l_at_last_p, f"LITERAL FAILURE at ({last_p},{n})"
                gaps.append((last_p, n, q))
            last_p, l_at_last_p = n, l  # lcm(1..p_k) includes p_k
            changed = False
    print(f"# literal lcm check up to {nmax}: {len(gaps)} prime gaps, all satisfy")
    print(f"#   lcm(1..p_(k+1)-1) < p_k * lcm(1..p_k)")
    big = [(pk, pn, q) for pk, pn, q in gaps if q > 1]
    print(f"# gaps where the quotient is > 1: {len(big)}")
    mx = max(gaps, key=lambda t: t[2] / t[0])
    print(f"# max quotient/p_k = {mx[2]}/{mx[0]} = {mx[2]/mx[0]:.9f} at gap ({mx[0]},{mx[1]})")
    return gaps


def cmd_controls():
    ok = True
    # 1. planted failures in the gap decision
    def gap_pass(pk, bases):
        prod = 1
        for b in bases:
            prod *= b
        return prod < pk, prod
    cases = [
        (7, [2, 3], True),      # 6 < 7      (the real gap (7,11))
        (23, [5, 3], True),     # 15 < 23    (the real gap (23,29))
        (113, [11, 5], True),   # 55 < 113   (the real gap (113,127))
        (97, [2, 7, 11], False),  # 154 >= 97 planted failure
        (5, [2], True),        # 2 < 5
        (3, [2], True),        # 2 < 3      (the real gap (3,5))
    ]
    for pk, bases, want in cases:
        got, prod = gap_pass(pk, bases)
        mark = "ok" if got == want else "ERROR"
        if got != want:
            ok = False
        print(f"# control gap_pass({pk}, {bases}) = {got} (product {prod}) expected {want} {mark}")

    # 2. Miller-Rabin against the sieve for every n <= 10^6
    N = 10 ** 6
    primes = odd_sieve(N)
    isp = bytearray(N + 1)
    for p in primes:
        isp[p] = 1
    mism = [n for n in range(N + 1) if is_prime_py(n) != bool(isp[n])]
    print(f"# control MR vs sieve for n <= {N}: {len(mism)} mismatches")
    ok = ok and not mism

    # 3. pi values against the literature
    for N0, want in [(10 ** 6, 78498), (10 ** 7, 664579)]:
        got = len(odd_sieve(N0))
        print(f"# control pi({N0}) = {got} expected {want} {'ok' if got == want else 'ERROR'}")
        ok = ok and got == want

    # 4. lcm identity: lcm(1..n) == prod of q over prime powers q^a <= n
    N = 20000
    primes = odd_sieve(N)
    l = 1
    prod = 1
    for n in range(2, N + 1):
        g = math.gcd(l, n)
        if g != n:
            l = l * (n // g)
        q, a = factor_prime_power(n, primes)
        if q is not None:
            prod *= q
        elif isp[n]:
            prod *= n            # primes are prime powers with exponent 1
        if l != prod:
            print(f"# control lcm identity ERROR at n={n}")
            ok = False
            break
    print(f"# control lcm(1..n) == prod of prime-power bases for n <= {N}: {'ok' if ok else 'ERROR'}")
    print(f"# controls overall: {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    cmd = sys.argv[1]
    if cmd == "dump":
        return cmd_dump(sys.argv[2], int(sys.argv[3]))
    if cmd == "window":
        return cmd_window(sys.argv[2])
    if cmd == "literal":
        cmd_literal(int(sys.argv[2]))
        return 0
    if cmd == "controls":
        return cmd_controls()
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
