#!/usr/bin/env python3
"""Independent verification for the Erdos #307 bounded search.

Everything here is recomputed from scratch with Fraction arithmetic and a
different algorithm than search.c:

 1. exact count lemma: minimal k with sum_{i<=k} 1/p_i >= 2;
 2. direct pairwise brute force over ALL pairs of prime sets (P,Q) with
    prod P, prod Q <= L, checking (sum 1/p)(sum 1/q) == 1 with Fractions --
    no use of the structural reduction -- and cross-checking the reduction
    predicate e_{|P|-1}(P) == prod Q and e_{|Q|-1}(Q) == prod P;
 3. the largest-prime lemma on random P: every prime factor of
    e_{n-1}(P) divides the denominator of 1/A in lowest terms;
 4. re-verification of the near-miss record printed by search.c.
"""
from fractions import Fraction
from itertools import combinations
import random
import sys


def primes_upto(n):
    sieve = bytearray([1]) * (n + 1)
    sieve[0:2] = b"\x00\x00"
    for i in range(2, int(n**0.5) + 1):
        if sieve[i]:
            sieve[i * i :: i] = bytearray(len(sieve[i * i :: i]))
    return [i for i in range(n + 1) if sieve[i]]


def factor(n):
    """Trial-division factorization; returns (prime list, squarefree bool)."""
    ps = primes_upto(int(n**0.5) + 2 if n > 1 else 2)
    fs, sq = [], True
    for p in ps:
        if p * p > n:
            break
        if n % p == 0:
            n //= p
            if n % p == 0:
                sq = False
            fs.append(p)
    if n > 1:
        fs.append(n)
    return fs, sq


def elem(k, S):
    """Elementary symmetric polynomial e_k(S), exact."""
    if k < 0 or k > len(S):
        return 0
    tot = 0
    for c in combinations(S, k):
        pr = 1
        for x in c:
            pr *= x
        tot += pr
    return tot


def rsum(S):
    return sum((Fraction(1, x) for x in S), Fraction(0))


# ---------------------------------------------------------------- 1. count lemma
ps = primes_upto(400)
s, k_min = Fraction(0), None
for k, p in enumerate(ps, 1):
    s += Fraction(1, p)
    if s >= 2:
        k_min = k
        break
print(f"[1] minimal k with sum of 1/p over first k primes >= 2 : k = {k_min}")

# ------------------------------------------------- 2. direct pairwise brute force
L = 1000
sets = []


def gen(start, cur, prod):
    sets.append(tuple(cur))
    for i in range(start, len(ps)):
        if ps[i] > L or prod * ps[i] > L:
            break
        gen(i + 1, cur + [ps[i]], prod * ps[i])


gen(0, [], 1)
info = {}
for S in sets:
    d = 1
    for p in S:
        d *= p
    info[S] = (rsum(S), d, elem(len(S) - 1, S) if S else 0)
hits = 0
red_hits = 0
checked = 0
for P in sets:
    A, d1, e1 = info[P]
    for Q in sets:
        checked += 1
        B, d2, e2 = info[Q]
        direct = (A * B == 1)
        red = (e1 == d2) and (e2 == d1) and not (set(P) & set(Q))
        if direct:
            hits += 1
        if red:
            red_hits += 1
        if direct != red:
            print(f"  MISMATCH P={P} Q={Q} direct={direct} reduction={red}")
            sys.exit(1)
print(f"[2] pairwise brute force: {len(sets)} prime sets, {checked} pairs, "
      f"direct solutions={hits}, reduction solutions={red_hits} (agree)")

# ------------------------------------- 3. largest-prime lemma on random P
random.seed(307)
checked_lemma = 0
for _ in range(200):
    n = random.randint(1, 5)
    P = tuple(sorted(random.sample(ps[:12], n)))
    d1 = 1
    for p in P:
        d1 *= p
    E = elem(len(P) - 1, P)
    A = Fraction(E, d1)
    if A == 0:
        continue
    inv = 1 / A  # denominator in lowest terms
    fs, _ = factor(E)
    for q in fs:
        if inv.denominator % q != 0:
            print(f"  LEMMA FAIL P={P} q={q} den(1/A)={inv.denominator}")
            sys.exit(1)
    checked_lemma += 1
print(f"[3] largest-prime lemma: {checked_lemma} random P, all factors of e_n-1(P) divide den(1/A)")

# ------------------------------------- 4. re-verify the near-miss record
# filled from the search log argument, if given
if len(sys.argv) > 1:
    d, E, F, P, Q = eval(sys.argv[1])  # (d, E, F, P, Q) literal from the log
    d1 = 1
    for p in P:
        d1 *= p
    E2 = elem(len(P) - 1, P)
    fs, sq = factor(E2)
    F2 = elem(len(fs) - 1, fs) if sq else None
    print(f"[4] near miss recheck: d1={d1} (log {d}) E={E2} (log {E}) "
          f"factors={fs} squarefree={sq} F={F2} (log {F})")
    assert d1 == d and E2 == E and sorted(fs) == sorted(Q) and F2 == F
    print("[4] OK: near-miss record recomputed exactly and matches")
else:
    print("[4] skipped (no near-miss literal supplied)")
print("VERIFY: ALL CHECKS PASSED")
