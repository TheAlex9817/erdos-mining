#!/usr/bin/env python3
"""Independent verification for the Erdos #942 package (pure Python stdlib).

Checks:
  1. Pure-Python prime-factor DFS enumeration of powerful numbers <= (N+1)^2-1
     gives the same g(1..N) histogram/events as the C++ enumerator at N=200000.
  2. Published 13-witness factorizations at n=269215142454 are independently
     checked by deterministic Miller-Rabin + exact multiplication + interval test,
     and compared with the integer-only single-n scan output.
  3. Full N=10^10 run: sums, first occurrences vs OEIS A119242, 12 g=11 records,
     slope/event count, published FNV-1a64 and SHA-256 digests.
  4. Extension run [10^12, 1.01*10^12): sums, weighted events, max g<=13.
  5. Integer-only C++ checker (window_exact, no floating event assignment)
     agrees with the main enumerator on four 2,000,000-wide windows near 10^12.
  6. Negative control: endpoints n^2 and (n+1)^2 are rejected by strict interval.
"""
import math
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
H942 = os.path.join(ROOT, "code", "h942")
EXACT = os.path.join(ROOT, "code", "window_exact")
check_count = 0


def ok(name, cond, detail=""):
    global check_count
    check_count += 1
    if not cond:
        print(f"FAIL: {name} {detail}")
        sys.exit(1)
    print(f"PASS: {name}" + (f" ({detail})" if detail else ""))


# ---------- independent powerful-number enumeration ----------
def primes_upto(n):
    if n < 2:
        return []
    sieve = bytearray(b"\x01") * (n + 1)
    sieve[0:2] = b"\x00\x00"
    for p in range(2, math.isqrt(n) + 1):
        if sieve[p]:
            sieve[p * p : n + 1 : p] = b"\x00" * (((n - p * p) // p) + 1)
    return [i for i in range(2, n + 1) if sieve[i]]


def enumerate_counts_by_factorization(N):
    """g(n) for 1<=n<=N via unique prime factorization (all exponents >=2)."""
    limit = (N + 1) * (N + 1) - 1
    primes = primes_upto(math.isqrt(limit))
    counts = [0] * (N + 1)

    def rec(start_idx, cur):
        if cur > 1:
            n = math.isqrt(cur)
            if n <= N and cur > n * n:  # strictly between n^2 and (n+1)^2
                counts[n] += 1
        for j in range(start_idx, len(primes)):
            p = primes[j]
            p2 = p * p
            if cur * p2 > limit:
                break
            v = cur * p2
            while v <= limit:
                rec(j + 1, v)
                if v > limit // p:
                    break
                v *= p

    rec(0, 1)
    return counts


def read_main_out(text):
    hist = {}
    first = {}
    events = None
    total = None
    for line in text.splitlines():
        m = re.match(r"TOTAL_N (\d+) EVENTS (\d+)", line)
        if m:
            total, events = int(m.group(1)), int(m.group(2))
        m = re.match(r"HIST (\d+) (\d+) FIRST (\d+)", line)
        if m:
            hist[int(m.group(1))] = int(m.group(2))
            first[int(m.group(1))] = int(m.group(3))
    return total, events, hist, first


# ---------- 1. small brute force vs C++ ----------
small_path = os.path.join(ROOT, "results", "small_200k_main.txt")
N_SMALL = 200000
main_small = open(small_path).read()
total_s, events_s, hist_s, first_s = read_main_out(main_small)
ok("small main range/event metadata", total_s == N_SMALL and events_s is not None)
counts = enumerate_counts_by_factorization(N_SMALL)
py_hist = {}
py_first = {}
for n in range(1, N_SMALL + 1):
    g = counts[n]
    py_hist[g] = py_hist.get(g, 0) + 1
    if g not in py_first:
        py_first[g] = n
ok("independent factorization DFS matches main histogram at N=200000",
   py_hist == hist_s, f"max g={max(py_hist)}")
ok("independent factorization DFS matches first occurrences at N=200000",
   py_first == first_s)
ok("small weighted event count matches",
   sum(k * v for k, v in py_hist.items()) == events_s)

# ---------- 2. witness factorizations at n=269215142454 ----------
def is_prime(n):
    if n < 2:
        return False
    small = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37]
    for p in small:
        if n % p == 0:
            return n == p
    d = n - 1
    s = 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in small:
        if a >= n:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        composite = True
        for _ in range(s - 1):
            x = (x * x) % n
            if x == n - 1:
                composite = False
                break
        if composite:
            return False
    return True


pub_path = os.path.join(ROOT, "results", "witness_13_published.txt")
n_pub = None
n2_pub = None
pub_numbers = []
pub_factor_lines = []
for line in open(pub_path):
    line = line.strip()
    if not line or line.startswith("#"):
        continue
    m = re.match(r"n = (\d+)", line)
    if m:
        n_pub = int(m.group(1))
    m = re.match(r"n2 = (\d+)", line)
    if m:
        n2_pub = int(m.group(1))
    m = re.match(r"(\d+)\s*=\s*(.+)$", line)
    if m:
        pub_numbers.append(int(m.group(1)))
        pub_factor_lines.append((int(m.group(1)), m.group(2)))
ok("published witness n and n^2", n_pub == 269215142454 and n2_pub == n_pub * n_pub)
ok("published list has 13 distinct sorted numbers",
   len(pub_numbers) == 13 and pub_numbers == sorted(set(pub_numbers)))
lo, hi = n_pub * n_pub, (n_pub + 1) * (n_pub + 1)
for m, fac in pub_factor_lines:
    prod = 1
    terms = fac.split("*")
    for term in terms:
        mm = re.fullmatch(r"(\d+)\^(\d+)", term.strip())
        assert mm, f"bad factor term {term}"
        p, e = int(mm.group(1)), int(mm.group(2))
        assert e >= 2, f"exponent <2 in {m}"
        assert is_prime(p), f"base {p} not prime in {m}"
        prod *= p ** e
    assert prod == m, f"factorization does not multiply for {m}"
    assert lo < m < hi, f"witness {m} not strictly in window"
ok("all 13 published factorizations multiply, prime bases, exponent>=2, in window", True)
ok("negative control: square endpoints excluded from strict-open witness list",
   lo not in pub_numbers and hi not in pub_numbers and min(pub_numbers) > lo and max(pub_numbers) < hi)

single_path = os.path.join(ROOT, "logs", "window_exact_single_269215142454.txt")
single_text = open(single_path).read()
ms = re.search(r"SINGLE (\d+) COUNT (\d+)", single_text)
ok("integer-only single-n scan count=13", bool(ms) and int(ms.group(1)) == n_pub and int(ms.group(2)) == 13)
hit_lines = re.findall(r"^HIT (\d+) (\d+) (\d+)$", single_text, re.M)
hits = [int(x[0]) for x in hit_lines]
ok("integer-only single-n scan lists exactly published 13 numbers",
   sorted(hits) == pub_numbers and len(hits) == 13)
for mm, aa, bb in hit_lines:
    mm, aa, bb = int(mm), int(aa), int(bb)
    assert mm == aa * aa * bb * bb * bb and lo < mm < hi, "bad HIT representation"
ok("all single-n HIT representations m=a^2*b^3 are powerful and in window", True)

# other single-n record scans
rec_file = os.path.join(ROOT, "logs", "window_exact_single_records.txt")
rec_text = open(rec_file).read()
for n_exp, c_exp in [(524827, 9), (180469424, 10), (472532614, 11), (78102676912, 12),
                     (1001611387900, 11), (1005503257715, 11), (1006811656232, 11),
                     (1008748359127, 12), (269215142454, 13)]:
    pat = rf"SINGLE {n_exp} COUNT (\d+)"
    m = re.search(pat, rec_text)
    ok(f"single-n scan g({n_exp})={c_exp}", bool(m) and int(m.group(1)) == c_exp)

# ---------- 3. full 1e10 run checks ----------
full_text = open(os.path.join(ROOT, "logs", "run_full_1e10.stdout.txt")).read()
total_f, events_f, hist_f, first_f = read_main_out(full_text)
ok("full N=10^10 range length", total_f == 10_000_000_000)
ok("full N=10^10 histogram sums to N", sum(hist_f.values()) == 10_000_000_000)
ok("full N=10^10 weighted count", sum(k * v for k, v in hist_f.items()) == events_f)
ok("full events=11725636648", events_f == 11_725_636_648)
known_hist = {0: 2761687950, 1: 3956387061, 2: 2311741190, 3: 769696205,
              4: 169782743, 5: 27057793, 6: 3300082, 7: 319624,
              8: 25497, 9: 1743, 10: 100, 11: 12}
ok("full histogram matches published 1e10 histogram", hist_f == known_hist)
a119242 = {0: 1, 1: 2, 2: 5, 3: 31, 4: 234, 5: 1822, 6: 3611, 7: 17329,
           8: 1511067, 9: 524827, 10: 180469424, 11: 472532614,
           12: 78102676912}
ok("first occurrences g=0..7 match A119242", all(first_f[k] == a119242[k] for k in range(8)))
ok("first occurrences g=8..11 match A119242",
   all(first_f[k] == a119242[k] for k in (8, 9, 10, 11)))
ok("max g for n<=1e10 is 11 (live h max=12)", max(hist_f) == 11)
records_11 = [int(x) for x in re.findall(r"^REC (\d+) 11$", full_text, re.M)]
known12 = [472532614, 2015400032, 2136293282, 2771315252, 3232204084,
           3274951320, 3470258553, 4785314012, 5105889373, 6111065433,
           8036398537, 8384868992]
ok("12 locations with g=11 (live h=12) match published list", sorted(records_11) == known12)
ok("published FNV1a64 digest of h(1..1e10)",
   "FNV1A64 6b9151e18648cf5f" in full_text)
ok("published SHA256 digest of h(1..1e10)",
   "SHA256 ada4c2a88b29a797c4d0dbb332024cce21475a0cb7174848073ffeab9fd127ee" in full_text)

# ---------- 4. extension checks ----------
ext_text = open(os.path.join(ROOT, "logs", "run_extension_1e10.stdout.txt")).read()
total_e, events_e, hist_e, first_e = read_main_out(ext_text)
ok("extension range length 10^10", total_e == 10_000_000_000)
ok("extension histogram sums to range length", sum(hist_e.values()) == 10_000_000_000)
ok("extension weighted events", sum(k * v for k, v in hist_e.items()) == events_e)
ok("extension max g <= 13 (no 14th strict-interval powerful in range)",
   max(hist_e) <= 13, f"max g={max(hist_e)}")

# ---------- 5. integer-only window comparisons near 1e12 ----------
def parse_main_lines(text):
    h = {}
    f = {}
    for line in text.splitlines():
        m = re.match(r"^HIST (\d+) (\d+) FIRST (\d+)$", line)
        if m:
            h[int(m.group(1))] = int(m.group(2))
            f[int(m.group(1))] = int(m.group(3))
    return h, f


def parse_exact_lines(text):
    h = {}
    f = {}
    for line in text.splitlines():
        m = re.match(r"^EXACT_HIST (\d+) (\d+) FIRST (\d+)$", line)
        if m:
            h[int(m.group(1))] = int(m.group(2))
            f[int(m.group(1))] = int(m.group(3))
    return h, f


for lo_w, hi_w in [(1000000000000, 1000002000000),
                   (1005000000000, 1005002000000),
                   (1008748000000, 1008750000000),
                   (1009998000000, 1010000000000)]:
    w = hi_w - lo_w
    out_main = subprocess.run([H942, str(lo_w), str(hi_w), str(w), "10"],
                              capture_output=True, text=True, check=True).stdout
    out_exact = subprocess.run([EXACT, "--range", str(lo_w), str(hi_w), str(w)],
                               capture_output=True, text=True, check=True).stdout
    hm, fm = parse_main_lines(out_main)
    he, fe = parse_exact_lines(out_exact)
    ok(f"window [{lo_w},{hi_w}) main vs integer-only exact", hm == he and fm == fe)

print(f"ALL CHECKS PASSED ({check_count} checks)")
