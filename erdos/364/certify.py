#!/usr/bin/env python3
"""Exact factor certificates for every consecutive powerful pair in a range.

Reads the files written by search.c (or verify_sieve.c):
    pairs_diff1.txt   lines "n n+1"
    pairs_diff2.txt   lines "n n+2"
    runs.txt          lines "start end len"
factors every reported number with deterministic Miller-Rabin + Pollard-Brent,
and checks, independently of the C search:

  * every factorisation multiplies back to the exact number;
  * every exponent is >= 2 (so each member is powerful);
  * for every (n, n+2) pair, a witness prime p with v_p(n+1) == 1 exactly
    (so n+1 is NOT powerful and no triple hides inside the pair);
  * no maximal run has length >= 3;
  * the (n, n+1) list equals the OEIS A060355 terms k with k+1 <= LIMIT;
  * the (n, n+2) list equals the OEIS A076445 terms k with k+2 <= LIMIT.

It also runs controls: definition vs. a^2 b^3 generation for n <= 20000,
documented pair certificates, negative controls, and a reference run scanner
on synthetic streams including a planted triple.

Usage: ./certify.py DIR LIMIT        (DIR holds the three pair files)
Writes DIR/certificates.txt.
"""
import hashlib
import math
import sys
from collections import Counter

# OEIS A060355 b-file (https://oeis.org/A060355/b060355.txt), 2026-12-23:
A060355 = [8, 288, 675, 9800, 12167, 235224, 332928, 465124, 1825200, 11309768,
           384199200, 592192224, 4931691075, 5425069447, 13051463048, 221322261600,
           443365544448, 865363202000, 8192480787000, 11968683934831, 13325427460800,
           15061377048200, 28821995554247, 48689748233307, 511643454094368,
           1558709801289000, 17050177433963583, 17380816062160328,
           36005300067391875, 208241673295152024, 590436102659356800,
           1402766523033033600, 1610006506595061124, 20057446674355970888,
           97286307456665386800, 117725514040791821024, 161461422688535037152,
           681362750825443653408, 3887785221910670811499]

# OEIS A076445 b-file (https://oeis.org/A076445/b076445.txt), 2026-12-23:
A076445 = [25, 70225, 130576327, 189750625, 512706121225, 13837575261123,
           99612037019889, 1385331749802025, 3743165875258953025,
           10114032809617941274225, 8905398244301708746029223,
           27328112908421802064005625, 73840550964522899559001927225]

# deterministic Miller-Rabin for every n < 2^64
MR_BASES = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)


def is_prime(n):
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in MR_BASES:
        a %= n
        if a == 0:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def _brent(n, c):
    y, r, q, m, g = 2, 1, 1, 128, 1
    ys = y
    while g == 1:
        x = y
        for _ in range(r):
            y = (y * y + c) % n
        k = 0
        while k < r and g == 1:
            ys = y
            for _ in range(min(m, r - k)):
                y = (y * y + c) % n
                q = q * (x - y) % n
            g = math.gcd(q, n)
            k += m
        r *= 2
    if g == n:
        while True:
            ys = (ys * ys + c) % n
            g = math.gcd(abs(x - ys), n)
            if g > 1:
                break
    return g


def factor(n):
    fs = Counter()
    stack = [n]
    while stack:
        m = stack.pop()
        if m == 1:
            continue
        if is_prime(m):
            fs[m] += 1
            continue
        d = _brent(m, 1) if m % 2 else 2
        tries = 1
        while d in (1, m):
            tries += 1
            d = _brent(m, tries)
        stack.append(d)
        stack.append(m // d)
    return dict(sorted(fs.items()))


def fmt(fs):
    return " * ".join(f"{p}^{e}" for p, e in fs.items())


def is_powerful_def(n):
    return n >= 1 and all(e >= 2 for e in factor(n).values())


def generation_set(N):
    out = set()
    b = 1
    while b ** 3 <= N:
        a = 1
        while a * a * b ** 3 <= N:
            out.add(a * a * b ** 3)
            a += 1
        b += 1
    return out


def scan(values):
    """Reference run scanner: maximal runs of consecutive integers."""
    runs, start, length, prev = [], None, 0, None
    for v in values:
        if prev is not None and v == prev + 1:
            length += 1
        else:
            if length >= 2:
                runs.append((start, prev, length))
            start, length = v, 1
        prev = v
    if length >= 2:
        runs.append((start, prev, length))
    return runs


def main():
    if len(sys.argv) != 3:
        sys.exit("usage: certify.py DIR LIMIT")
    d = sys.argv[1].rstrip("/")
    LIMIT = int(sys.argv[2])
    out = []

    def emit(s=""):
        out.append(s)

    # ---- controls -------------------------------------------------------
    N0 = 20000
    gen = generation_set(N0)
    defn = {n for n in range(1, N0 + 1) if is_powerful_def(n)}
    assert gen == defn, "definition and a^2 b^3 generation disagree"
    emit(f"control: definition == a^2b^3 generation for n <= {N0} ({len(defn)} values)")

    for a, b in ((8, 9), (288, 289), (12167, 12168), (675, 676), (9800, 9801)):
        assert all(e >= 2 for e in factor(a).values())
        assert all(e >= 2 for e in factor(b).values())
    emit("control: documented pairs (8,9), (288,289), (12167,12168), (675,676), (9800,9801) certify")
    for n in (2, 3, 6, 10, 12, 18, 28, 50, 99):
        assert not is_powerful_def(n)
    emit("control: negative cases 2,3,6,10,12,18,28,50,99 are rejected by the definition")

    assert scan([1, 4, 8, 9, 16, 25, 27, 72, 100, 101, 102, 108]) == \
        [(8, 9, 2), (100, 102, 3)], "scanner control failed"
    assert scan([25, 27]) == [] and scan([100, 101, 102])[-1][2] == 3
    emit("control: reference scanner finds the planted triple 100,101,102 and the run 8-9")

    # ---- pair certificates ---------------------------------------------
    p1 = [tuple(map(int, l.split())) for l in open(f"{d}/pairs_diff1.txt") if l.strip()]
    p2 = [tuple(map(int, l.split())) for l in open(f"{d}/pairs_diff2.txt") if l.strip()]
    runs = [tuple(map(int, l.split())) for l in open(f"{d}/runs.txt") if l.strip()]

    assert all(b == a + 1 for a, b in p1), "pairs_diff1 entries are not n, n+1"
    assert all(b == a + 2 for a, b in p2), "pairs_diff2 entries are not n, n+2"
    assert all(l < 3 for _, _, l in runs), "a run of length >= 3 was found: TRIPLE"
    assert [(a, b) for a, b, l in runs if l == 2] == p1, "runs and pairs_diff1 disagree"
    emit(f"control: no run of length >= 3; {len(runs)} maximal runs, all of length 2")

    for n, m in p1:
        fn, fm = factor(n), factor(m)
        assert math.prod(p ** e for p, e in fn.items()) == n
        assert math.prod(p ** e for p, e in fm.items()) == m
        assert all(e >= 2 for e in fn.values()) and all(e >= 2 for e in fm.values())
        emit(f"pair1 {n} {m} : {n} = {fmt(fn)} ; {m} = {fmt(fm)}")

    for n, m in p2:
        fn, fm, fc = factor(n), factor(m), factor(n + 1)
        assert math.prod(p ** e for p, e in fn.items()) == n
        assert math.prod(p ** e for p, e in fm.items()) == m
        assert math.prod(p ** e for p, e in fc.items()) == n + 1
        assert all(e >= 2 for e in fn.values()) and all(e >= 2 for e in fm.values())
        witness = [p for p, e in fc.items() if e == 1]
        assert witness, "middle of a diff-2 pair is powerful: TRIPLE"
        emit(f"pair2 {n} {m} : {n} = {fmt(fn)} ; {n+1} = {fmt(fc)} "
             f"(witness {witness[0]}^1) ; {m} = {fmt(fm)}")

    # ---- OEIS cross-check ----------------------------------------------
    e1 = [k for k in A060355 if k + 1 <= LIMIT]
    e2 = [k for k in A076445 if k + 2 <= LIMIT]
    got1 = [n for n, _ in p1]
    got2 = [n for n, _ in p2]
    assert got1 == e1, f"A060355 mismatch: {got1} vs {e1}"
    assert got2 == e2, f"A076445 mismatch: {got2} vs {e2}"
    emit(f"OEIS: all {len(e1)} A060355 terms k with k+1 <= {LIMIT} appear exactly, in order")
    emit(f"OEIS: all {len(e2)} A076445 terms k with k+2 <= {LIMIT} appear exactly, in order")

    text = "\n".join(out) + "\n"
    open(f"{d}/certificates.txt", "w").write(text)
    print(text, end="")
    print(f"certificates sha256: {hashlib.sha256(text.encode()).hexdigest()}")
    print(f"pairs differing by 1: {len(p1)}")
    print(f"pairs differing by 2: {len(p2)}")
    print("triples: 0")


if __name__ == "__main__":
    main()
