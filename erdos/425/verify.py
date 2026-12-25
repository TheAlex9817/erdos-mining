#!/usr/bin/env python3
"""Independent verification for the Erdős #425 (r=4) extension package.

Standard library only. Re-checks:
  * all stored witnesses directly from the definition (distinct products of 4-subsets),
  * monotonicity steps and comparison with the published F_4 table (n <= 83),
  * published r=2 (OEIS A400464, 64 terms) and r=3 (jartox11, n<=97) tables,
  * the relation/duality lemmas on all small subsets and random sets,
  * the sample values in the problem page / prior submission.
It does not re-run the exhaustive upper-bound searches; those are recorded in logs/
and summarised in results/.
"""
import os, sys, random
from itertools import combinations
from math import prod, gcd

HERE = os.path.dirname(os.path.abspath(__file__))

# Published F_4(n), n = 1..83, from the 2026-12-24 submission q7bsjv.
PUB_F4 = list(map(int, (
    "1 2 3 4 5 5 6 6 7 7 "
    "8 8 9 9 9 10 11 11 12 12 "
    "12 12 13 13 14 14 14 14 15 15 "
    "16 17 17 17 17 17 18 18 18 18 "
    "19 19 20 20 20 20 21 21 22 22 "
    "22 22 23 23 23 23 23 23 24 24 "
    "25 25 25 26 26 26 27 27 27 27 "
    "28 28 29 29 29 29 29 29 30 30 "
    "31 31 32").split()))
# OEIS A400464 (strict pair products), first 64 terms.
OEIS_F2 = list(map(int, (
    "1 2 3 4 5 5 6 6 7 7 8 9 10 10 10 11 12 12 13 13 13 14 15 15 "
    "16 16 16 16 17 17 18 19 19 19 20 20 21 21 21 21 22 23 24 24 "
    "24 24 25 25 26 26 26 27 28 28 28 29 29 29 30 30 31 31 31 31").split()))
# F_3(n), n = 1..97, from submission fq6are (2026-12-22).
PUB_F3 = list(map(int, (
    "1 2 3 4 5 5 6 6 7 7 "
    "8 8 9 9 9 10 11 11 12 12 "
    "12 12 13 13 14 14 14 14 15 16 "
    "17 17 17 17 17 17 18 18 18 19 "
    "20 20 21 21 21 21 22 22 23 23 "
    "23 23 24 24 25 25 25 25 26 26 "
    "27 27 27 27 27 27 28 29 29 29 "
    "30 30 31 31 31 31 31 31 32 32 "
    "33 33 34 34 34 34 34 34 35 35 "
    "35 35 35 35 36 36 37").split()))
# A401472 (all subset products distinct, g(n)), first 43 terms.
PUB_G = list(map(int, (
    "0 1 2 3 4 4 5 5 6 6 7 7 8 8 8 9 10 10 11 11 11 11 12 12 "
    "13 13 13 13 14 14 15 16 16 16 16 16 17 17 17 17 18 18 19").split()))

def primes_upto(N):
    return [p for p in range(2, N+1) if all(p % d for d in range(2, int(p**0.5)+1))]

def good(A, r):
    """Definition: products of r distinct elements are all distinct."""
    P = [prod(c) for c in combinations(A, r)]
    return len(P) == len(set(P))

def free4(A):
    """No disjoint equal-product k-subsets for k=2,3,4. Equivalent to good(A,4) for |A|>=7."""
    A = list(A)
    for k in (2, 3, 4):
        L = {}
        for c in combinations(A, k):
            pr = prod(c)
            for t in L.get(pr, ()):
                if not (set(t) & set(c)):
                    return False
            L.setdefault(pr, []).append(c)
    return True

def read_witnesses(path):
    W = {}
    for line in open(path):
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        head, body = line.split(':')
        n, k = map(int, head.split())
        A = [int(x) for x in body.split()]
        if n in W:
            raise SystemExit(f'duplicate witness for n={n}')
        if len(A) != k or len(set(A)) != k or not (A and min(A) >= 1 and max(A) <= n):
            raise SystemExit(f'bad witness line for n={n}')
        W[n] = A
    return W

def main():
    wpath = os.path.join(HERE, 'results', 'witnesses_F4.txt')
    W = read_witnesses(wpath)
    N = max(W)
    ok = True
    def check(cond, msg):
        nonlocal ok
        print(('ok   ' if cond else 'FAIL ') + msg)
        ok = ok and bool(cond)

    check(sorted(W) == list(range(1, N+1)), f'witness rows present for every n=1..{N}')
    F = {n: len(W[n]) for n in W}
    # Direct definition check on every witness
    bad = []
    for n, A in W.items():
        if not good(A, 4):
            bad.append(n)
    check(not bad, f'all {len(W)} witnesses have distinct products of 4 distinct elements (direct definition check)')

    # Monotonic steps; prime property
    steps_ok = all(0 <= F[n] - F[n-1] <= 1 for n in range(2, N+1))
    check(steps_ok, f'F_4(n-1) <= F_4(n) <= F_4(n-1)+1 for n=2..{N}')
    ps = primes_upto(N)
    check(all(F[p] == F[p-1] + 1 for p in ps if p >= 2),
          'F_4(p) = F_4(p-1)+1 at every prime p (necessary condition)')

    # Published table comparison
    if N >= 83:
        check(all(F[n] == PUB_F4[n-1] for n in range(1, 84)),
              'F_4(n) agrees with the published table q7bsjv for all n<=83')
    else:
        check(all(F[n] == PUB_F4[n-1] for n in range(1, N+1)),
              f'F_4(n) agrees with published q7bsjv for n<= {N}')

    # Consistency with r=2, r=3 published tables (implies F_4 <= F_2,F_3 where applicable)
    check(len(OEIS_F2) == 64 and all(OEIS_F2[i] <= OEIS_F2[i+1] for i in range(63)),
          'OEIS A400464 internal monotonicity (64 terms)')
    check(all(OEIS_F2[p-1] == OEIS_F2[p-2] + 1 for p in primes_upto(64) if p >= 2),
          'A400464 prime increment property')
    check(len(PUB_F3) == 97 and all(PUB_F3[i] <= PUB_F3[i+1] for i in range(96)),
          'published F_3 table internal monotonicity (97 terms)')
    upto3 = min(N, 97)
    check(all(F[n] <= PUB_F3[n-1] for n in range(9, upto3+1)),
          f'F_4(n) <= F_3(n) for n=9..{upto3} (necessary)')
    upto2 = min(N, 64)
    check(all(F[n] <= OEIS_F2[n-1] for n in range(9, upto2+1)),
          f'F_4(n) <= F_2(n)=A400464 for n=9..{upto2} (necessary)')

    # Published structural checks from the prior submission
    check(all(F[n] == PUB_G[n-1] + 1 for n in range(1, 44)),
          'F_4(n) = g(n)+1 = A401472(n)+1 for n=1..43')
    extra = [4, 9, 16, 25, 32, 49, 64, 81]
    formula = lambda n: 1 + sum(p <= n for p in ps) + sum(e <= n for e in extra)
    check(all(F[n] == formula(n) for n in range(32, 84)),
          'F_4(n) = 1 + pi(n) + #{4,9,16,25,32,49,64,81 <= n} for n=32..83')

    # Sample checks: n=6, {1,2,3,4,5} works, {1..6} fails via 1*6=2*3
    check(good([1,2,3,4,5], 4) and not good([1,2,3,4,5,6], 4),
          'sample n=6: {1,2,3,4,5} is 4-good, {1,...,6} is not (1*6=2*3)')
    E = [3,5,8,9,10,12]
    check(good(E, 4) and good(E, 2) and 3*10*12 == 5*8*9,
          'sample E={3,5,8,9,10,12}: 4-good, 2-good, yet 3-relation 3*10*12=5*8*9')

    # Equivalence: free (no disjoint equal-product k-subsets, k=2,3,4) iff all k-subset products distinct
    eqbad = 0; eqcases = 0
    for m in range(2, 11):
        for A in combinations(range(1, 13), m):
            eqcases += 1
            A = list(A)
            dup = False
            for k in (2, 3, 4):
                if k <= len(A):
                    P = [prod(c) for c in combinations(A, k)]
                    if len(P) != len(set(P)):
                        dup = True; break
            if free4(A) == dup:
                eqbad += 1
    check(eqbad == 0, f'free-set vs unique-k-subset-product criterion on {eqcases} small sets ({eqbad} mismatches)')

    # Direct enumeration of Lemma 1(i)/(ii) and Lemma 2 for small sets
    bad1 = bad2 = bad3 = 0; c1 = c2 = c3 = 0
    for m in range(2, 13):
        for A in combinations(range(1, 13), m):
            A = list(A)
            rel = {k: (not free4(A) and any(
                set(X).isdisjoint(Y) and prod(X) == prod(Y)
                for X in combinations(A, k) for Y in combinations(A, k))) for k in (2,3,4)}
            # use definition-level relations
            rel = {}
            for k in (2,3,4):
                d = {}
                okk = False
                for c in combinations(A, k):
                    pr = prod(c)
                    for t in d.get(pr, ()):
                        if set(t).isdisjoint(c):
                            okk = True
                    d.setdefault(pr, []).append(c)
                rel[k] = okk
            for r in range(2, m+1):
                g = good(A, r)
                if not any(rel.get(k, False) for k in range(2, r+1)):
                    c1 += 1
                    if not g: bad1 += 1
                for k in range(2, r+1):
                    if m >= r + k and g:
                        c2 += 1
                        if rel.get(k, False): bad2 += 1
                if r < m:
                    c3 += 1
                    if g != good(A, m-r): bad3 += 1
    check(bad1 == 0, f'Lemma 1(i): {c1} small cases ({bad1} failures)')
    check(bad2 == 0, f'Lemma 1(ii): {c2} small cases ({bad2} failures)')
    check(bad3 == 0, f'Lemma 2 duality: {c3} small cases ({bad3} failures)')

    # Upper-bound logs and plateau logic
    ub_path = os.path.join(HERE, 'results', 'upper_bounds.txt')
    U = {}
    for line in open(ub_path):
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        parts = line.split()
        n, v, prog, logrel = int(parts[0]), int(parts[1]), parts[2], parts[3]
        logpath = os.path.join(HERE, logrel)
        txt = open(logpath).read()
        tag = f'BOUND F4({n}) <= {v}'
        check(tag in txt, f'upper-bound log {logrel} contains "{tag}"')
        U[n] = v
        check(F[n] == v, f'table F_4({n}) matches plateau value {v}')
    # Monotonic plateau consequences from the recorded upper bounds
    for n, v in U.items():
        check(all(F[k] <= v for k in range(1, n + 1)),
              f'step monotonicity + bound at {n} gives F_4(k) <= {v} for k <= {n}')
    if 96 in U:
        check(F[97] == U[96] + 1, 'prime 97: F_4(97) = F_4(96)+1')
        check(all(F[k] == 33 for k in range(89, 97)), 'plateau 89..96 has value 33')
        check(all(F[k] == 32 for k in range(84, 89)), 'plateau 84..88 has value 32')
    # Controls and core maxima recorded in the logs
    c82 = open(os.path.join(HERE, 'logs', 'decision82_control.log')).read()
    check('BOUND F4(82) <= 31' in c82,
          'control: decision search at published N=82 returns F_4(82) <= 31')
    l82 = open(os.path.join(HERE, 'logs', 'decision82_lower_control.log')).read()
    check('LARGER' in l82,
          'negative control: lowered bound at N=82 finds a larger set')
    c96 = open(os.path.join(HERE, 'logs', 'coremax96.out')).read()
    check('max=11' in c96 and 'N=96' in c96,
          'core maximum at N=96 recorded: V0(96)=11')
    c100 = open(os.path.join(HERE, 'logs', 'coremax100.out')).read()
    check('max=12' in c100 and 'N=100' in c100,
          'core maximum at N=100 recorded: V0(100)=12')

    print(f'verified witnesses for n=1..{N}; max F_4 = {F[N]}')
    if not ok:
        print('VERIFY: FAIL'); sys.exit(1)
    print('VERIFY: OK')

if __name__ == '__main__':
    main()
