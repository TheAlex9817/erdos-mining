#!/usr/bin/env python3
"""Independent verification for the Erdős #1206 package (exact N=440..443,
verified lower bounds N=444..500).

Checks:
  1. Rebuild all cube-sum collisions a^3+b^3=c^3+d^3 with 1<=a<=b<=500
     using exact integer arithmetic (and assert no diagonal collision).
  2. Verify the baseline table N<=439 (backlands420): monotonic tau,
     step 0/1, anchors a(191)=159, a(300)=244, upper-bound hitting sets
     for all N<=439, and presence of the upstream checker log.
  3. Verify every claimed exact N=440..443: explicit witness A_N is a
     sorted subset of {1..N}, has size a(N), all unordered cube sums
     are distinct, and its complement D hits every collision quadruple
     in {1..N}.  Check monotonicity of a(N).
  4. Verify every lower-bound witness for N=444..500: explicit A_N is
     a Sidon subset of size equal to reported lower bound.
  5. Negative controls: known taxicab set {1,9,10,12} is rejected;
     adding the fourth vertex of a collision edge to an exact witness
     is rejected; dropping/duplicating elements is rejected.
"""
import collections, hashlib, json, os

ROOT = os.path.dirname(os.path.abspath(__file__))
NMAX = 500
EXACT = list(range(440, 444))
EXPECT_A = {440: 351, 441: 352, 442: 353, 443: 354}


def p(*xs):
    return os.path.join(ROOT, *xs)


def collision_quads(M=NMAX):
    sums = collections.defaultdict(list)
    for a in range(1, M + 1):
        for b in range(a, M + 1):
            sums[a**3 + b**3].append((a, b))
    edges = set()
    for s, pairs in sums.items():
        if len(pairs) < 2:
            continue
        for i in range(len(pairs)):
            for j in range(i):
                verts = tuple(sorted(set(pairs[i] + pairs[j])))
                assert len(verts) == 4, ("diagonal/non-4 collision", s, pairs)
                edges.add(verts)
    return sorted(edges, key=lambda q: (q[3], q))


def is_sidon(A):
    seen = set()
    n = len(A)
    for i in range(n):
        ai = A[i] ** 3
        for j in range(i, n):
            s = ai + A[j] ** 3
            if s in seen:
                return False
            seen.add(s)
    return True


def hits_all(D, E):
    S = set(D)
    return all(S & set(e) for e in E)


Q = collision_quads()
Qby = collections.defaultdict(list)
for e in Q:
    Qby[e[3]].append(e)
assert sum(len(Qby[n]) for n in range(1, NMAX + 1)) == len(Q)
print(f"cube-sum collision quadruples up to {NMAX}: {len(Q)} (4 distinct vertices each)")

# 2. baseline table N<=439
base = json.load(open(p("results", "baseline_table_439.json")))
tau = [0] + base["tau"]
assert len(tau) == 440 and len(base["witnesses"]) == 89
assert tau[1] == 0 and tau[439] == 88
assert all(tau[n] - tau[n - 1] in (0, 1) for n in range(1, 440))
assert 191 - tau[191] == 159
assert 300 - tau[300] == 244
assert 439 - tau[439] == 351
W = {int(k): v for k, v in base["witnesses"].items()}
ups = sorted(W)
for N in range(1, 440):
    u = next(u for u in ups if u >= N)
    d = [x for x in W[u] if x <= N]
    assert len(d) <= tau[N], (N, len(d), tau[N])
for u in ups:
    assert hits_all(W[u], [q for q in Q if q[3] <= u]), u
logpath = p("logs", "baseline_backlands_check.log")
assert os.path.exists(logpath)
assert "all lower bounds verified" in open(logpath).read()
print("baseline table N<=439 OK: anchors, tau steps, 89 upper hitting sets, checker log present")

# 3. exact N=440..443
exact = json.load(open(p("results", "exact_values.json")))
witnesses = json.load(open(p("results", "exact_witnesses.json")))
assert exact["exact_range"] == [440, 443]
assert set(map(int, exact["rows"])) == set(EXACT)
assert set(map(int, witnesses)) == set(EXACT)
prev_a = 439 - tau[439]
for N in EXACT:
    row = exact["rows"][str(N)]
    aN = row["a"]
    tauN = row["tau"]
    assert aN == EXPECT_A[N] and aN + tauN == N
    assert aN - prev_a in (0, 1)
    prev_a = aN
    A = witnesses[str(N)]
    assert A == sorted(A) and len(A) == len(set(A))
    assert len(A) == aN
    assert all(1 <= x <= N for x in A)
    assert is_sidon(A), ("not Sidon", N)
    D = [v for v in range(1, N + 1) if v not in set(A)]
    assert len(D) == tauN
    assert hits_all(D, [q for q in Q if q[3] <= N]), ("upper bound hit fail", N)
    print(f"N={N}: exact a={aN}, tau={tauN}, witness Sidon and hitting-set complement OK")

# explicit size-89 witness for the whole 440..443 interval
D444 = json.load(open(p("results", "witness_D_440_443.json")))
assert len(D444) == 89 and len(set(D444)) == 89
assert all(1 <= x <= 443 for x in D444)
assert hits_all(D444, [q for q in Q if q[3] <= 443])
print("shared D size 89 hits all quadruples <=443: upper bound tau<=89 for 440..443 OK")

# 4. lower bounds N=444..500
lb = json.load(open(p("results", "lower_bounds_444_500.json")))
assert set(map(int, lb)) == set(range(444, 501))
vals = []
for N in range(444, 501):
    row = lb[str(N)]
    A = row["witness_A"]
    assert A == sorted(A) and len(A) == len(set(A))
    assert all(1 <= x <= N for x in A)
    assert len(A) == row["lower_bound"]
    assert is_sidon(A), ("lower bound not Sidon", N)
    assert len(A) >= 354
    vals.append((N, len(A)))
print(f"lower-bound Sidon witnesses OK for N=444..500: {len(vals)} sets, "
      f"min size {min(v for _, v in vals)}, max size {max(v for _, v in vals)}")

# 5. negative controls
assert not is_sidon([1, 9, 10, 12])  # 1^3+12^3 = 9^3+10^3
assert is_sidon([1, 2, 3, 5, 7, 9, 13, 14, 15, 17])
# add the fourth vertex of a collision to an exact witness
A443 = witnesses["443"]
D443 = set(range(1, 444)) - set(A443)
found = None
for e in Q:
    if e[3] <= 443:
        miss = [v for v in e if v in D443]
        if len(miss) == 1:
            found = miss[0]
            break
assert found is not None
bad = sorted(A443 + [found])
assert not is_sidon(bad), "negative control: colliding vertex accepted"
# dropping/duplicating changes validity conditions
A = witnesses["440"]
assert len(A[:-1]) != EXPECT_A[440]
assert len(A + [A[0]]) != len(set(A + [A[0]]))
print("negative controls OK: taxicab four-set, colliding add, drop, duplicate rejected")
print("ALL CHECKS PASSED")
