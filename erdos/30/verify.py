#!/usr/bin/env python3
"""Independent verification for the Erdos #30 package (A143824 / A003022).

Standard library only. It checks:
  * the stored OEIS b-files and the correspondence between A003022 and A143824,
  * every optimal ruler row in A106683 is a valid Golomb ruler of the stated length,
  * explicit extremal Sidon subsets of {1,...,N} for every N=0..587,
  * the elementary endpoint-gap lemma giving the new exact term h(587)=28,
  * a fresh independent Python exhaustive search for OGR(k), k=2..9,
  * the stored C++ exact-search witness/UNSAT log for k=2..13,
  * the 29-mark length-623 ruler giving lower bound h(624)>=29 (not exact).

It does not re-run the 1.25-billion-node C++ k=13 search; for k<=9 it runs a
fresh small search in Python.
"""
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "results")

TARGET = {2: 1, 3: 3, 4: 6, 5: 11, 6: 17, 7: 25, 8: 34, 9: 44, 10: 55,
          11: 72, 12: 85, 13: 106, 14: 127, 15: 151, 16: 177, 17: 199,
          18: 216, 19: 246, 20: 283, 21: 333, 22: 356, 23: 372, 24: 425,
          25: 480, 26: 492, 27: 553, 28: 585}

ok = True


def check(cond, msg):
    global ok
    print(("ok   " if cond else "FAIL ") + msg)
    if not cond:
        ok = False


def parse_bfile(path):
    d = {}
    for line in open(path):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        a, b = line.split()
        d[int(a)] = int(b)
    return d


def is_golomb(marks):
    """Strictly increasing integer marks with all pairwise differences distinct."""
    n = len(marks)
    if n == 0:
        return True
    if any(marks[i] >= marks[i + 1] for i in range(n - 1)):
        return False
    diffs = set()
    for i in range(n):
        for j in range(i + 1, n):
            d = marks[j] - marks[i]
            if d <= 0 or d in diffs:
                return False
            diffs.add(d)
    return len(diffs) == n * (n - 1) // 2


def is_sidon_sums(marks):
    """All unordered sums a+b with a<=b (repetition allowed) are distinct."""
    n = len(marks)
    sums = set()
    for i in range(n):
        for j in range(i, n):
            s = marks[i] + marks[j]
            if s in sums:
                return False
            sums.add(s)
    return len(sums) == n * (n + 1) // 2


# ---------------------------------------------------------------- references
h_ref = parse_bfile(os.path.join(RES, "ref_oeis_A143824_b.txt"))
g_ref = parse_bfile(os.path.join(RES, "ref_oeis_A003022_b.txt"))
check(sorted(h_ref) == list(range(0, 587)), "A143824 b-file has consecutive n=0..586 (587 terms)")
check(sorted(g_ref) == list(range(2, 29)), "A003022 b-file has consecutive n=2..28 (27 terms)")
check(all(g_ref[k] == TARGET[k] for k in g_ref), "A003022 b-file matches embedded published OGR values k=2..28")

# Parse A106683 flattened marks rows 1..28
vals = []
for line in open(os.path.join(RES, "ref_oeis_A106683_marks.txt")):
    if line.strip():
        vals.append(int(line.split()[1]))
check(len(vals) == 28 * 29 // 2 == 406, "A106683 b-file has 406 flattened entries")
rows = {}
idx = 0
for k in range(1, 29):
    rows[k] = vals[idx:idx + k]
    idx += k
for k in range(1, 29):
    m = rows[k]
    if k == 1:
        good = m == [0]
    else:
        good = (m[0] == 0 and m[-1] == g_ref[k] and len(m) == k and is_golomb(m))
    check(good, f"A106683 row {k}: {k}-mark Golomb ruler of length {g_ref.get(k, 0)}")
    if k <= 6:
        check(is_sidon_sums([x + 1 for x in m]), f"A106683 row {k}: shifted witness is Sidon by sums too")

# ---------------------------------------------------- A003022 -> A143824 map
G = {1: 0}
for k in range(2, 29):
    G[k] = g_ref[k]


def h_from_G(N, g29_lb=587):
    """max k with G(k) <= N-1; for N<=587, order 29 is excluded by g29_lb=587."""
    best = 0
    for k in range(1, 29):
        if G[k] <= N - 1:
            best = max(best, k)
    assert N - 1 < g29_lb or N > 587
    return best


mism = [N for N in range(0, 587) if h_from_G(N) != h_ref[N]]
check(not mism, "h(N)=max{k: A003022(k)<=N-1} reproduces all A143824 b-file terms n=0..586 (0 mismatches)")

# ------------------------------------------- new exact term h(587)=28 lemma
# If a 29-mark ruler had length L <= 586, let a and b be its positive endpoint
# gaps. Deleting the first or last mark gives a 28-mark Golomb ruler of length
# L-a or L-b, both >= G(28)=585, so a,b <= L-585 <= 1. Then a=b=1, impossible
# because all differences of a Golomb ruler are distinct. Hence L >= 587 and
# there is no 29-mark subset of {1,...,587}; together with a 28-mark witness,
# h(587)=28.
possible_short_29 = []
for L in range(0, 587):
    for a in (1, 2):
        for b in (1, 2):
            if a != b and L - a >= G[28] and L - b >= G[28]:
                possible_short_29.append((L, a, b))
check(not possible_short_29,
      "endpoint-gap lemma: no 29-mark ruler of length <=586 (so h(587)<=28)")
check(h_from_G(587) == 28 and 28 not in (h_ref.get(587),), "h(587)=28 is beyond the A143824 b-file (which ends at 586)")
check(rows[28][0] == 0 and rows[28][-1] == 585 and len(rows[28]) == 28,
      "witness for h(587)=28 exists: 28-mark ruler of length 585 fits in {1,...,587}")

# ------------------------------------------------------- extremal sets table
exp_path = os.path.join(RES, "extremal_sidon_sets_0_587.txt")
exp = {}
for line in open(exp_path):
    line = line.strip()
    if not line or line.startswith("#"):
        continue
    head, body = line.split(":")
    N, k = map(int, head.split())
    marks = list(map(int, body.split()))
    if N in exp:
        check(False, f"duplicate row for N={N}")
    exp[N] = (k, marks)
check(sorted(exp) == list(range(0, 588)), "extremal_sidon_sets_0_587.txt has one row for every N=0..587")

bad_rows = []
sums_bad = []
for N in range(0, 588):
    k, marks = exp[N]
    expected_k = h_ref[N] if N <= 586 else 28
    good = (k == expected_k and len(marks) == k and len(set(marks)) == k)
    if k > 0:
        good = good and marks == sorted(marks) and marks[0] >= 1 and marks[-1] <= N
    if not good or not is_golomb(marks):
        bad_rows.append(N)
    if not is_sidon_sums(marks):
        sums_bad.append(N)
check(not bad_rows, "all 588 extremal rows: k matches expected h(N), marks in [1,N], differences distinct")
check(not sums_bad, "all 588 extremal rows: unordered sums a+b (a<=b) distinct (independent sum check)")

# ------------------------------------- independent small Python exhaustive search
# A compact independent implementation. Uses only exact G values already
# established for smaller orders in this loop, not the current target.
def has_ruler(k, L, known):
    if k == 0:
        return []
    if k == 1:
        return [0]
    if L < 0:
        return None
    marks = [0] * k
    def dfs(i, used):
        if i == k:
            return True
        lo = marks[i - 1] + 1
        if known[i + 1] > lo:
            lo = known[i + 1]
        hi = L - known[k - i]
        if k >= 3 and i == 1 and hi > L // 2:
            hi = L // 2
        for x in range(lo, hi + 1):
            mask = 0
            for j in range(i):
                mask |= 1 << (x - marks[j])
            if used & mask:
                continue
            marks[i] = x
            if dfs(i + 1, used | mask):
                return True
        return False
    return marks[:] if dfs(1, 0) else None


known = {1: 0}
t_py = time.time()
small_ok = True
for k in range(2, 10):
    L = TARGET[k]
    known[k] = 0  # current order not yet proved; do not use it as a bound
    run = has_ruler(k, L - 1, known)
    wit = has_ruler(k, L, known)
    good = (run is None and wit is not None and is_golomb(wit))
    if not good:
        small_ok = False
        print(f"FAIL Python exhaustive k={k} L={L} unsat_run={run} witness={wit}")
    known[k] = L
check(small_ok, f"independent Python exhaustive search confirms OGR(k)=A003022(k) for k=2..9 ({time.time()-t_py:.2f}s)")

# ------------------------------------------- stored C++ exact log k=2..13
log_path = os.path.join(RES, "independent_ogr_exact.txt")
if not os.path.exists(log_path):
    log_path = os.path.join(HERE, "logs", "independent_ogr_search.log")
txt = open(log_path).read() if os.path.exists(log_path) else ""
unsat = {}
wit = {}
for line in txt.splitlines():
    if line.startswith("UNSAT "):
        parts = dict(p.split("=") for p in line.split()[1:] if "=" in p)
        unsat[int(parts["k"])] = parts
    elif line.startswith("WITNESS "):
        head, marks_s = line.split(" marks=")
        parts = dict(p.split("=") for p in head.split()[1:] if "=" in p)
        wit[int(parts["k"])] = (parts, list(map(int, marks_s.split(","))))
check(sorted(wit) == list(range(2, 14)), "stored C++ search has witnesses for every k=2..13")
check(sorted(unsat) == list(range(2, 14)), "stored C++ search has completed UNSAT records for every k=2..13")
cpp_ok = True
for k in range(2, 14):
    if k not in wit or k not in unsat:
        cpp_ok = False
        continue
    parts, marks = wit[k]
    good = (int(parts["L"]) == TARGET[k] and len(marks) == k and is_golomb(marks)
            and marks[0] == 0 and marks[-1] == TARGET[k]
            and int(unsat[k]["maxlen"]) == TARGET[k] - 1
            and unsat[k].get("complete") == "1")
    if not good:
        cpp_ok = False
        print(f"FAIL C++ record k={k}")
check(cpp_ok, "stored C++ witnesses and UNSAT runs prove locality of OGR(k)=A003022(k) for k=2..13")

# ------------------------------------------- beyond-frontier lower bound
bpath = os.path.join(RES, "beyond_587_witness_29_623.txt")
bline = [l for l in open(bpath) if l.strip() and not l.startswith("#")][-1]
head, body = bline.split(":")
b_k, b_len = map(int, head.split())
b_marks = list(map(int, body.split()))
check(b_k == 29 and b_len == 623 and len(b_marks) == 29 and b_marks[0] == 0
      and b_marks[-1] == 623 and is_golomb(b_marks),
      "29-mark Golomb ruler length 623 is valid (gives lower bound h(N)>=29 for N>=624)")
check(is_sidon_sums([x + 1 for x in b_marks]),
      "shifted 29-mark witness is Sidon by unordered sums (subset of {1,...,624})")

print()
print("Exact frontier established here: h(N) for N=0..587 (new value h(587)=28 beyond b-file n<=586).")
print("Independent local exhaustive OGR proof: k<=13 (N<=106); k=14..28 rely on published OGR optima.")
print("Beyond N=587: lower bound h(624)>=29 from the length-623 ruler; exact h(588..623) NOT claimed.")
print("VERIFY: " + ("OK" if ok else "FAILED"))
sys.exit(0 if ok else 1)
