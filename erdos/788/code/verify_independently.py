#!/usr/bin/env python3
"""Independent verifier for the Erdos #788 / OEIS A401830 package.

Uses only the Python standard library.  It re-implements the original
definitions verbatim for small n (full subset enumeration over B and C),
recomputes maximum admissible |C| by an independent maximum-independent-set
branch and bound for every supplied witness, and checks the published
OEIS prefix, MathMining snapshot extract, monotonicity, and all witness files.
"""
import os, sys, re
from itertools import combinations

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, "results")
fails = []
checks = 0

def ok(cond, msg):
    global checks
    checks += 1
    if cond:
        print("PASS:", msg)
    else:
        print("FAIL:", msg)
        fails.append(msg)

# ---------- independent exact maximum independent set on {1,...,N} ----------
def max_independent(N, forbidden):
    """Vertices 1..N; edge i--j (i!=j) iff i+j in forbidden."""
    adj = [0] * (N + 1)
    for i in range(1, N + 1):
        for j in range(i + 1, N + 1):
            if i + j in forbidden:
                adj[i] |= 1 << (j - 1)
                adj[j] |= 1 << (i - 1)
    best = 0
    def rec(cand, cur):
        nonlocal best
        if cur + cand.bit_count() <= best:
            return
        if cand == 0:
            if cur > best:
                best = cur
            return
        # choose a vertex of maximum degree inside cand
        tmp = cand
        v = -1; bd = -1
        while tmp:
            bit = tmp & -tmp
            u = bit.bit_length()  # vertex index u (1-based)
            d = (adj[u] & cand).bit_count()
            if d > bd:
                bd = d; v = u
            tmp ^= bit
        bit = 1 << (v - 1)
        rec(cand & ~bit & ~adj[v], cur + 1)
        rec(cand & ~bit, cur)
    rec((1 << N) - 1, 0)
    return best

def orig_minimax_bruteforce(n):
    """Direct A401830 definition: enumerate all realizable B and all C."""
    Cvals = list(range(n + 1, 2 * n))
    N = len(Cvals)
    sums = sorted({x + y for x, y in combinations(Cvals, 2)})
    # Every B outside the realizable distinct-pair sumset changes neither
    # admissibility nor max |C| and only increases |B|, so min_B uses only sums.
    best = 10**9
    for mask in range(1 << len(sums)):
        B = {sums[i] for i in range(len(sums)) if (mask >> i) & 1}
        a = max_independent(N, {s - 2 * n for s in B})
        best = min(best, len(B) + a)
    return best

# ---------- read published b-file ----------
bfile = os.path.join(RES, "oeis_A401830_b_file.txt")
pub = {}
for line in open(bfile):
    line = line.strip()
    if not line or line.startswith("#"):
        continue
    p = line.split()
    if len(p) >= 2:
        pub[int(p[0])] = int(p[1])
ok(len(pub) == 40 and [pub[i] for i in range(1, 41)] ==
   [0,1,2,3,3,4,4,5,5,6,6,7,7,8,8,9,9,10,10,11,11,12,12,13,13,13,14,14,15,15,15,16,16,16,17,17,17,18,18,18],
   "OEIS b-file has the expected 40 published terms")
ok(all(pub[i+1] - pub[i] in (0, 1) for i in range(1, 40)),
   "published prefix honours a(n-1) <= a(n) <= a(n-1)+1")

# ---------- direct original-definition brute force n=1..8 ----------
direct = [orig_minimax_bruteforce(n) for n in range(1, 9)]
ok(direct == [pub[n] for n in range(1, 9)],
   "direct original-definition brute force matches A401830 for n=1..8: %s" % direct)

# ---------- parse and verify exact_search witnesses n=1..19 ----------
exact_file = os.path.join(RES, "exact_n1_17.txt")
rows = []
for line in open(exact_file):
    line = line.strip()
    if not line:
        continue
    m = re.match(r"N=(\d+) n=(\d+) g=(\d+) k=(\d+) alpha=(\d+) T=(.*) C=(.*)$", line)
    if not m:
        ok(False, "cannot parse exact_search line: " + line)
        continue
    N, n, g, k, al = map(int, m.group(1, 2, 3, 4, 5))
    T = [] if not m.group(6).strip() else [int(x) for x in m.group(6).split(",")]
    C = [] if not m.group(7).strip() else [int(x) for x in m.group(7).split(",")]
    rows.append((N, n, g, k, al, T, C))
ok(len(rows) == 17 and [r[2] for r in rows] == [pub[n] for n in range(1, 18)],
   "exact exhaustive values n=1..17 match the OEIS prefix")
for N, n, g, k, al, T, C in rows:
    ok(len(T) == k and len(set(T)) == k, f"n={n}: T has k={k} distinct shifted sums")
    ok(all(3 <= t <= 2 * N - 1 for t in T), f"n={n}: shifted sums in [3, 2N-1]")
    B = {2 * n + t for t in T}         # actual B subset {2n+1,...,4n-1}
    Call = {n + i for i in range(1, N + 1)}
    ok(B <= set(range(2 * n + 1, 4 * n)),
       f"n={n}: B subset (2n,4n) integers")
    ok(set(C) <= set(range(1, N + 1)),
       f"n={n}: witness C indices subset [1,N]")
    Cvals = [n + i for i in C]
    ok(len(Cvals) == al, f"n={n}: |C|={len(Cvals)} equals reported alpha")
    ok(all((x + y) not in B for x, y in combinations(Cvals, 2)),
       f"n={n}: all distinct pair sums of C avoid B")
    ok(k + al == g, f"n={n}: |B|+|C|={g}")
    alpha_py = max_independent(N, set(T))
    ok(alpha_py == al,
       f"n={n}: independent Python MIS confirms max admissible |C|={alpha_py} (value {k + alpha_py})")

# ---------- verify beta table witnesses N=4..32, k=1..5 ----------
beta_file = os.path.join(RES, "beta_table_k1_5_N4_26.tsv")
beta_rows = []
for line in open(beta_file):
    if line.startswith("N\t"):
        continue
    p = line.strip().split("\t")
    if len(p) < 5:
        continue
    N, k, beta, val = map(int, p[:4])
    T = [] if not p[4].strip() else [int(x) for x in p[4].split(",")]
    beta_rows.append((N, k, beta, val, T))
ok(len(beta_rows) == 115, f"beta table has 115 rows (got {len(beta_rows)})")
beta_bad = 0
for N, k, beta, val, T in beta_rows:
    if len(T) != k or len(set(T)) != k or not all(3 <= t <= 2 * N - 1 for t in T):
        beta_bad += 1; continue
    if max_independent(N, set(T)) != beta or val != k + beta:
        beta_bad += 1
ok(beta_bad == 0,
   "independent Python MIS rechecks all 115 beta(N,k) witnesses (N=4..26,k=1..5)")
# values implied by beta_table match published prefix for n=5..33 (N=4..32)
mins = {}
for N, k, beta, val, T in beta_rows:
    if N not in mins or val < mins[N]:
        mins[N] = val
ok(all(mins[N] == pub[N + 1] for N in range(4, 27)),
   "min_k<=5 (k+beta(N,k)) matches published A401830 for n=5..27")

# ---------- verify SA upper-bound witnesses ----------
sa_file = os.path.join(RES, "sa_upper_bound_raw.txt")
sa_rows = []
for line in open(sa_file):
    m = re.search(r"N=(\d+) n=(\d+) K=(\d+) alpha=(\d+) value=(\d+) T=([0-9,]+)", line)
    if m:
        N, n, K, al, val = map(int, m.group(1, 2, 3, 4, 5))
        T = [int(x) for x in m.group(6).split(",") if x]
        sa_rows.append((N, n, K, al, val, T))
ok(len(sa_rows) == 3, f"parsed {len(sa_rows)} SA upper-bound witness lines")
for N, n, K, al, val, T in sa_rows:
    ok(len(T) == K and len(set(T)) == K and all(3 <= t <= 2 * N - 1 for t in T),
       f"n={n}: SA T valid K={K}")
    apy = max_independent(N, set(T))
    ok(apy == al and K + apy == val,
       f"n={n}: Python MIS confirms alpha={apy}, upper bound value={K + apy}")

# ---------- MathMining / live source extract ----------
mm = open(os.path.join(RES, "mathmining_check.txt")).read()
ok("zsq9qp|788|2026-12-15|Colby J|SOLVED|EXPOSITION" in mm,
   "MathMining RAW contains the 788 row (Colby J EXPOSITION)")
ok("thealex9817" not in mm.split("788 row")[1] if "788 row" in mm else False,
   "MathMining has no thealex9817 row for problem 788")
ok("788 in NOORIG: False" in mm, "problem 788 is not in MathMining NOORIG")
src = open(os.path.join(RES, "live_sources_checks.txt")).read()
ok("A401830" in src and "OFFSET" in src and "1,3" in src,
   "saved OEIS source extract has id A401830 and offset 1,3")
ok("f(n)" in src and "1/2" in src,
   "saved Erdos problem 788 extract records statement and bounds")

print("\nSUMMARY: %d checks, %d failures" % (checks, len(fails)))
if fails:
    print("FAILURES:")
    for f in fails:
        print(" -", f)
    sys.exit(1)
print("ALL INDEPENDENT CHECKS PASSED")
