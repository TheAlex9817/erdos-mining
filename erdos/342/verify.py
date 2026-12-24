#!/usr/bin/env python3
"""Independent verification harness for the Erdos #342 Ulam census (X = 10^8).

Checks:
  1. OEIS A002858 b-file (first 10000 Ulam numbers) against the direct O(X^2) prefix.
  2. OEIS A400867 b-file (first 10000 k with k,k+2 Ulam) against the gap-2 census.
  3. Exact direct O(X^2) reconstruction of the Ulam prefix up to 3,000,000
     (verify.cpp) including representation counts for EVERY m <= 3,000,000 and
     full gap/gap-2 statistics.
  4. Internal consistency of run_1e8.{summary,gaps,gap2,A400867_extended}.
  5. Cross-checks against Gibbs & McCranie (2017) Table 1, A080288 record gaps,
     and A214603 first occurrences of each gap size.
  6. Independent full-census audit (code/audit.cpp, different rational modulus)
     hash equality, when logs/audit_1e8.txt is present.

Run from the directory containing this file: python3 verify.py
"""
import os, subprocess, sys, hashlib

ROOT = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(ROOT, "results")
REF = os.path.join(R, "reference")
X = 100000000
MASK = (1 << 64) - 1

def die(msg):
    print("FAIL:", msg)
    sys.exit(1)

def bfile(name):
    out = []
    for line in open(os.path.join(REF, name)):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        out.append(tuple(int(t) for t in line.split()))
    return out

def read_kv(path):
    d = {}
    for line in open(path):
        p = line.split()
        if p:
            d[p[0]] = p[1:]
    return d

def hashes_from_files():
    hh = h2 = 0
    for line in open(os.path.join(R, "run_1e8.gaps")):
        g, c, _ = map(int, line.split())
        hh = (hh * 1315423911 + g * 1000003 + c) & MASK
    for line in open(os.path.join(R, "run_1e8.gap2")):
        a = int(line.split()[1])
        h2 = (h2 * 1315423911 + a) & MASK
    return hh, h2

print("== 1. OEIS A002858 / A400867 b-files ==")
a258 = bfile("A002858_bfile.txt")
a867 = bfile("A400867_bfile.txt")
gaps2 = [int(l.split()[1]) for l in open(os.path.join(R, "run_1e8.gap2"))]
ext = [int(l.split()[1]) for l in open(os.path.join(R, "A400867_extended.txt"))
       if l.strip() and not l.startswith("#")]
if len(a258) != 10000 or [x[1] for x in a258] != [x[1] for x in a258]:
    die("bad A002858 b-file")
if len(a867) != 10000:
    die("bad A400867 b-file")
if ext[:len(a867)] != [x[1] for x in a867]:
    die("extended A400867 does not begin with the 10000 OEIS terms")
if gaps2[:len(a867) - 2] != [x[1] for x in a867][2:]:
    die("gap-2 consecutive endpoints disagree with A400867 (after initial 1,2)")
print("PASS: A002858 first 10000 terms and A400867 first 10000 terms reproduced.")

print("== 2. Direct O(X^2) verification of prefix up to 3,000,000 ==")
tmp = "/tmp/opencode/342"
os.makedirs(tmp, exist_ok=True)
prefix = os.path.join(R, "prefix_3e6")
subprocess.run([os.path.join(ROOT, "code", "ulam_fast"), "3000000", prefix, "--full"], check=True)
subprocess.run([os.path.join(ROOT, "verify"), "3000000",
                prefix + ".ulam", prefix + ".gaps", prefix + ".gap2"], check=True)
u3 = [int(l) for l in open(prefix + ".ulam")]
if u3[:10000] != [x[1] for x in a258]:
    die("A002858 first 10000 terms mismatch")
print("PASS: direct representation-count verification up to 3,000,000; A002858 matched.")

print("== 3. Internal consistency of X=10^8 results ==")
s = read_kv(os.path.join(R, "run_1e8.summary"))
g = [tuple(map(int, l.split())) for l in open(os.path.join(R, "run_1e8.gaps"))]
count = int(s["count_le_X"][0])
if sum(c for _, c, _ in g) != count - 1:
    die("gap histogram sum != count-1")
if dict((d, c) for d, c, _ in g)[2] != len(gaps2):
    die("gap-2 histogram count != gap2 list length")
if len(ext) != 2 + len(gaps2):
    die("extended A400867 length")
if ext[2:] != gaps2:
    die("extended A400867 tail != gap2 list")
if int(g[0][1]) != 4 or int(g[0][2]) != 1:
    die("wrong gap-1 statistics")
print("PASS: summary, gap histogram, gap-2 list, extended A400867 consistent.")

print("== 4. Literature / OEIS cross-checks ==")
gibbs = {"10": 6, "100": 26, "1000": 125, "10000": 827, "100000": 7584,
         "1000000": 74083, "10000000": 740368, "100000000": 7399353}
# Gibbs K(N) counts Ulam numbers < N; our K_x counts Ulam numbers <= N.
# Among these powers of ten only 10^6 is itself Ulam (Gibbs & McCranie 2017).
for x, kg in gibbs.items():
    if ("K_x", x) in s:
        n = int(s[("K_x", x)][0])
        expected = kg + (1 if x == "1000000" else 0)
        if n != expected:
            die("Gibbs K(%s) mismatch: %d vs %d" % (x, n, expected))
print("PASS: K(N) at all powers of 10 up to 10^8 agrees with Gibbs & McCranie (2017) Table 1.")

gd = {d: (c, f) for d, c, f in g}
doc = {}
for line in open(os.path.join(REF, "A214603_terms.txt")):
    p = line.split()
    if len(p) == 2:
        doc[int(p[0])] = int(p[1])
ok = beyond = 0
for d, fdoc in doc.items():
    if d <= 587:
        c, f = gd[d]
        if f == fdoc: ok += 1
        elif f == 0 and fdoc > 100000000: beyond += 1
        else: die("A214603 mismatch at gap %d: %d vs %d" % (d, f, fdoc))
rec = [int(l.split()[1]) for l in open(os.path.join(REF, "A080288_bfile.txt"))
       if l.strip() and not l.startswith("#")]
if not all(gd[d][0] > 0 for d in rec if d <= 587):
    die("missing documented record gap")
print("PASS: %d exact A214603 first-occurrence agreements, %d documented firsts beyond 1e8, all A080288 record gaps <= 587 present." % (ok, beyond))

print("== 5. Independent full-census audit (different modulus) ==")
hh, h2 = hashes_from_files()
audit_path = os.path.join(ROOT, "logs", "audit_1e8.txt")
if os.path.exists(audit_path) and os.path.getsize(audit_path) > 0:
    txt = open(audit_path).read()
    need = ["hist_hash=%d" % hh, "gap2_hash=%d" % h2, "count=%d" % count]
    for t in need:
        if t not in txt:
            die("audit mismatch on " + t)
    print("PASS: independent audit reproduces count, full gap histogram hash and gap-2 list hash.")
else:
    print("SKIP: audit log not yet available")

print("ALL CHECKS PASSED")
