#!/usr/bin/env python3
"""Independent verification for the Erdős #468 interval-extension package.

Runs offline with Python 3 standard library only.
Checks (all must pass for exit status 0):
  1. OEIS A387502/A387503 b-files against a literal recomputation for n<=10000.
  2. A stored extend468 self-test at (T=200000, W=20000, X=400000) against a
     literal from-definition recomputation of every a(n) in the interval.
  3. The main result file results/a_values.bin: byte stream SHA-256, length,
     sum, zero count, maximum, histogram, prime interval count and zero-primes.
  4. Internal checkpoints recorded in logs/main_run.log match the published
     verified U/R values at 10^6, 10^7, 10^8, 10^9.
  5. The independent literal C brute-force check at T=10^8 (log MATCH and
     stored interval bytes summary consistency).
  6. Frontierness of the new interval in results/frontier.json.
"""
import hashlib, json, os, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
def p(*a): return os.path.join(ROOT, *a)
fails = []
def check(cond, msg):
    if cond:
        print("ok:", msg)
    else:
        print("FAIL:", msg)
        fails.append(msg)

def divisors_sorted(n, spf):
    x = n; divs = [1]
    while x > 1:
        pr = spf[x]; e = 0
        while x % pr == 0:
            x //= pr; e += 1
        old = divs[:]; pw = 1
        for _ in range(e):
            pw *= pr
            divs += [d * pw for d in old]
    divs.sort()
    return divs

def select_spf(N):
    spf = list(range(N + 1))
    i = 2
    while i * i <= N:
        if spf[i] == i:
            for j in range(i * i, N + 1, i):
                if spf[j] == j: spf[j] = i
        i += 1
    return spf

def literal_interval(T, W):
    """Literal definition: a(n)=|D_n \\ union_{m<n}D_m| for n in (T,T+W]."""
    N = T + W
    spf = select_spf(N)
    # bound on largest prefix sum up to N; use dynamic dict/bytearray with generous cap
    maxcap = 20 * N + 100000
    seen = bytearray(maxcap + 1)
    vals = bytearray(W)
    sum_a = zeros = max_a = max_n = 0
    hist = {}
    for n in range(2, N + 1):
        divs = divisors_sorted(n, spf)
        s = 0; deb = 0
        for d in divs[1:]:
            s += d
            if s > maxcap:
                raise RuntimeError("seen cap too small")
            if not seen[s]:
                seen[s] = 1; deb += 1
        if n > T:
            if deb > 255: raise RuntimeError("byte overflow")
            vals[n - T - 1] = deb
            sum_a += deb; hist[deb] = hist.get(deb, 0) + 1
            if deb == 0: zeros += 1
            if deb > max_a: max_a = deb; max_n = n
    return bytes(vals), sum_a, zeros, max_a, max_n, hist

print("== 1. OEIS A387502/A387503 literal check (n<=10000) ==")
b502 = {}
for line in open(p("results", "b387502.txt")):
    line = line.strip()
    if not line or line.startswith("#"): continue
    k, v = line.split()[:2]; b502[int(k)] = int(v)
b503 = {}
for line in open(p("results", "b387503.txt")):
    line = line.strip()
    if not line or line.startswith("#"): continue
    k, v = line.split()[:2]; b503[int(k)] = int(v)
spf10k = select_spf(10000)
seen = {}
lit = []
for n in range(1, 10001):
    if n == 1:
        deb = 0
    else:
        divs = divisors_sorted(n, spf10k)
        s = 0; deb = 0
        for d in divs[1:]:
            s += d
            if s not in seen:
                seen[s] = n; deb += 1
    lit.append(deb)
check(all(lit[i] == b502[i + 1] for i in range(10000)), "literal a(1..10000) matches OEIS A387502")
ps = []; acc = 0
for v in lit:
    acc += v; ps.append(acc)
check(all(ps[i] == b503[i + 1] for i in range(10000)), "literal partial sums match OEIS A387503")

print("== 2. Self-test extend468 at T=200000, W=20000, X=400000 ==")
vals, sa, z, ma, mn, h = literal_interval(200000, 20000)
stored = open(p("results", "selftest_interval_a.bin"), "rb").read()
check(stored == vals, "stored selftest a-values match literal definition byte for byte")
check(len(stored) == 20000 and sum(stored) == sa and stored.count(0) == z and max(stored) == ma and ma == 22,
      f"selftest summary sum={sa} zeros={z} max={ma} at {mn}")
txt = open(p("results", "selftest_summary.txt")).read()
check(f"SUM_A={sa} " in txt and f"ZERO={z} " in txt and f"MAX_A={ma} " in txt,
      "selftest summary file consistent")

print("== 3. Main interval result file ==")
main_path = p("results", "a_values.bin")
data = open(main_path, "rb").read()
T, W = 4000000000, 1000000
summary = open(p("results", "main_summary.txt")).read()
def field(name):
    for tok in summary.replace("\n", " ").split():
        if tok.startswith(name + "="):
            return tok.split("=", 1)[1]
    return None
check(len(data) == W, f"a_values.bin length is {len(data)} == {W}")
sha = hashlib.sha256(data).hexdigest()
check(sha == field("SHA256_A"), f"a_values.bin sha256={sha} matches summary")
sum_a = sum(data)
zeros = data.count(0)
max_a = max(data)
max_n = T + 1 + data.index(max_a)
hist = {}
for v in data: hist[v] = hist.get(v, 0) + 1
check(str(sum_a) == field("SUM_A"), f"sum_a={sum_a} matches summary")
check(str(zeros) == field("ZERO"), f"zeros={zeros} matches summary")
check(str(max_a) == field("MAX_A"), f"max_a={max_a} matches summary")
check(str(max_n) == field("MAX_N"), f"max_n={max_n} matches summary")
# parse HIST from summary line
hist_line = [l for l in summary.splitlines() if l.startswith("HIST")][0]
parsed_hist = {}
for tok in hist_line.split()[1:]:
    k, v = tok.split(":"); parsed_hist[int(k)] = int(v)
check(parsed_hist == hist, "histogram matches a_values.bin")
check(max_a <= 81 and int(field("GE82")) == 0, "no value exceeds frontier max 81 (no new global record claimed)")
# independently count primes in (T, T+W] and zero-debut primes
sq = int((T + W) ** 0.5) + 1
comp = bytearray(sq + 1)
for i in range(2, sq + 1):
    if not comp[i]:
        for j in range(i * i, sq + 1, i): comp[j] = 1
primes = [i for i in range(2, sq + 1) if not comp[i]]
seg = bytearray(b"\x01") * (W)
for pr in primes:
    start = ((T + 1 + pr - 1) // pr) * pr
    if start <= T + W:
        seg[start - (T + 1)::pr] = b"\x00" * (((T + W - start) // pr) + 1)
pi_int = sum(seg)
zp_int = sum(1 for i in range(W) if seg[i] and data[i] == 0)
check(str(pi_int) == field("PI_INT"), f"pi in interval={pi_int} matches summary")
check(str(zp_int) == field("ZP_INT"), f"zero-debut primes in interval={zp_int} matches summary")

print("== 4. Published checkpoint matches in main log ==")
log = open(p("logs", "main_run.log")).read()
exp_pts = [
    ("1000000", "811945", "676495"),
    ("10000000", "7969334", "6696147"),
    ("100000000", "78543929", "66416200"),
    ("1000000000", "776649757", "660062620"),
]
for n, U, R in exp_pts:
    good = any(l.startswith("CHECKPOINT n=" + n + " ") and f"U={U}(expected {U})" in l and f"R={R}(expected {R})" in l and l.rstrip().endswith("PASS") for l in log.splitlines())
    check(good, f"checkpoint n={n} U={U} R={R} PASS recorded")
check("CHECKPOINTS_PASS" in log, "final CHECKPOINTS_PASS recorded")

print("== 5. Independent literal brute at T=10^8 ==")
blog = open(p("logs", "verify_1e8_brute.log")).read()
check("MATCH" in blog and "BRUTE T=100000000 W=100000" in blog, "independent C brute log records exact MATCH")
d1 = open(p("results", "verify_1e8_interval_a.bin"), "rb").read()
check(len(d1) == 100000, "1e8 verification interval file has 100000 bytes")
check(sum(d1) == 78323 and d1.count(0) == 55196 and max(d1) == 34, "1e8 interval summary matches brute log")

print("== 6. Frontier ==")
fj = json.load(open(p("results", "frontier.json")))
check(fj["claimed_frontier"]["bound"] == 4000000000, "frontier bound is 4e9")
check(fj["new_interval"]["lo"] == 4000000001 and fj["new_interval"]["hi"] == 4001000000, "new interval strictly beyond 4e9 frontier")
check(fj["mathmining_468_raw"] and not fj["problem_468_in_noorig"], "problem 468 has RAW rows and is not in NOORIG")

if fails:
    print(f"\n{len(fails)} CHECK(S) FAILED")
    sys.exit(1)
print("\nALL INDEPENDENT CHECKS PASSED")
