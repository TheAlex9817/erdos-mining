#!/usr/bin/env python3
"""Independent verification for the Erdos #322 (k=4) exact census package.

Uses only the Python standard library. It:
  1. re-derives the total unordered quadruple counts at 5e8, 1e10, 1e11
     by an independent pair-splitting + Fenwick counting algorithm;
  2. checks all internal histogram/entry/ordered identities;
  3. checks the 5e8 checkpoint against the independent dense-array program
     (code/dense_check.c, results/dense_5e8_hist.txt, logs/dense_5e8.log);
  4. reproduces the previously verified 10^10 frontier exactly (histogram,
     distinct count, entries, records, and all 2,587 candidate rows);
  5. directly enumerates all representations for every record and first
     occurrence by an independent pair-sum lookup, plus extremal and
     sampled candidate rows from the new range;
  6. checks the recorded frontier snapshot (mathmining RAW/NOORIG, the
     two erdosproblemaday submissions, OEIS anchors).

Exit 0 and final line "VERIFY: OK" if every check passes.
"""
import os, sys, re, hashlib, time
from collections import Counter

ROOT = os.path.dirname(os.path.abspath(__file__))
T0 = time.time()

def P(*parts):
    return os.path.join(ROOT, *parts)

def fail(msg):
    print("FAIL:", msg)
    sys.exit(1)

def check(cond, msg):
    if not cond:
        fail(msg)

def elapsed():
    return time.time() - T0

# ----------------------------------------------------------------------
# parse results
# ----------------------------------------------------------------------
REC_PATH = P("results", "census_1e11_records.txt")
CAND_PATH = P("results", "census_1e11_candidates_u_ge_8.txt")
CAND10_PATH = P("results", "census_1e11_candidates_1e10.txt")
PRIOR_CAND_PATH = P("results", "prior_candidates_u_ge_8_1e10.txt")
DENSE_HIST_PATH = P("results", "dense_5e8_hist.txt")
DENSE_LOG_PATH = P("logs", "dense_5e8.log")

def parse_records(path):
    out = {"checkpoints": {}, "records": [], "first": {}, "hist": {},
           "final": None, "header": None}
    txt = open(path, encoding="utf-8").read().splitlines()
    for line in txt:
        if line.startswith("N="):
            m = re.match(r"N=(\d+) amax=(\d+) quadruples=(\d+) chunks=(\d+)$", line)
            check(m is not None, "bad header line: " + line)
            out["header"] = tuple(int(x) for x in m.groups())
        elif line.startswith("CHECKPOINT_"):
            m = re.match(r"CHECKPOINT_(\S+) distinct=(\d+) entries=(\d+) "
                         r"ordered=(\d+) best_unordered=(\d+) best_ordered=(\d+) "
                         r"max_u=(\d+)$", line)
            check(m is not None, "bad checkpoint line: " + line)
            lab = m.group(1)
            out["checkpoints"][lab] = {
                "distinct": int(m.group(2)), "entries": int(m.group(3)),
                "ordered": int(m.group(4)), "best_u": int(m.group(5)),
                "best_o": int(m.group(6)), "max_u": int(m.group(7))}
        elif line.startswith("RECORD_UNORDERED"):
            m = re.match(r"RECORD_UNORDERED u=(\d+) n=(\d+) ordered=(\d+)$", line)
            check(m is not None, "bad RECORD_UNORDERED: " + line)
            out["records"].append(("U", int(m.group(2)), int(m.group(1)), int(m.group(3))))
        elif line.startswith("RECORD_ORDERED"):
            m = re.match(r"RECORD_ORDERED o=(\d+) n=(\d+) unordered=(\d+)$", line)
            check(m is not None, "bad RECORD_ORDERED: " + line)
            out["records"].append(("O", int(m.group(2)), int(m.group(3)), int(m.group(1))))
        elif line.startswith("FIRST_EXACT"):
            m = re.match(r"FIRST_EXACT u=(\d+) n=(\d+) ordered=(\d+)$", line)
            check(m is not None, "bad FIRST_EXACT: " + line)
            out["first"][int(m.group(1))] = (int(m.group(2)), int(m.group(3)))
        elif line.startswith("FINAL"):
            m = re.match(r"FINAL N=(\d+) quadruples=(\d+) entries=(\d+) distinct=(\d+) "
                         r"ordered=(\d+) best_unordered=(\d+) best_ordered=(\d+) "
                         r"max_u=(\d+) hist_sum_distinct=(\d+) "
                         r"hist_weighted_entries=(\d+) checks_ok=(\d+)$", line)
            check(m is not None, "bad FINAL: " + line)
            keys = ["N", "quadruples", "entries", "distinct", "ordered",
                    "best_unordered", "best_ordered", "max_u",
                    "hist_sum_distinct", "hist_weighted_entries", "checks_ok"]
            out["final"] = {k: int(v) for k, v in zip(keys, m.groups())}
    for mm in re.finditer(r"HIST (\d+) (\d+)", "\n".join(txt)):
        out["hist"][int(mm.group(1))] = int(mm.group(2))
    check(out["header"] is not None, "missing header")
    check(out["final"] is not None, "missing FINAL")
    return out

def parse_candidates(path):
    rows = []
    for ln, line in enumerate(open(path, encoding="utf-8"), 1):
        line = line.strip()
        if not line:
            continue
        p = line.split()
        check(len(p) == 3, "candidate line %d malformed" % ln)
        rows.append(tuple(int(x) for x in p))
    return rows

def parse_hist_file(path):
    h = {}
    for line in open(path, encoding="utf-8"):
        line = line.strip()
        if not line:
            continue
        a, b = line.split()
        h[int(a)] = int(b)
    return h

def hist_stats(h):
    return sum(h.values()), sum(u * c for u, c in h.items())

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

# ----------------------------------------------------------------------
# independent total count: unordered pairs + Fenwick over min base
# ----------------------------------------------------------------------
def fourth_powers(N):
    pw = [0]
    a = 1
    while True:
        x = a * a * a * a
        if x > N:
            break
        pw.append(x)
        a += 1
    return pw  # pw[a] = a^4, len-1 = amax

def count_total_quadruples(N):
    """Count 1<=a<=b<=c<=d with a^4+b^4+c^4+d^4 <= N.

    For each unordered pair p=(a,b), count pairs q=(c,d) with c>=b and
    s_p+s_q<=N using offline sorting by sum and a Fenwick tree on c.
    """
    pw = fourth_powers(N)
    amax = len(pw) - 1
    pairs = []
    for a in range(1, amax + 1):
        pa = pw[a]
        if pa + pa > N:
            break
        for b in range(a, amax + 1):
            s = pa + pw[b]
            if s > N:
                break
            pairs.append((s, a, b))
    pairs.sort()
    tree = [0] * (amax + 2)
    def add(i):
        while i <= amax:
            tree[i] += 1
            i += i & -i
    def pref(i):
        s = 0
        while i > 0:
            s += tree[i]
            i -= i & -i
        return s
    ptr = 0
    added = 0
    total = 0
    np = len(pairs)
    for s, a, b in reversed(pairs):
        lim = N - s
        while ptr < np and pairs[ptr][0] <= lim:
            add(pairs[ptr][1])
            added += 1
            ptr += 1
        # q with min base c >= b
        total += added - pref(b - 1)
    return total

# ----------------------------------------------------------------------
# independent direct representation enumeration for one n
# ----------------------------------------------------------------------
def build_pair_sum_index(max_n):
    pw = fourth_powers(max_n)
    amax = len(pw) - 1
    by_sum = {}
    pairs = []
    for a in range(1, amax + 1):
        pa = pw[a]
        for b in range(a, amax + 1):
            s = pa + pw[b]
            if s > max_n:
                break
            pairs.append((a, b, s))
            by_sum.setdefault(s, []).append((a, b))
    pairs.sort(key=lambda t: t[2])
    return pairs, by_sum

def weight4(a, b, c, d):
    if a == d:
        return 1
    if a == c or b == d:
        return 4
    if a == b and c == d:
        return 6
    if a == b or b == c or c == d:
        return 12
    return 24

def direct_counts(n, pairs, by_sum):
    """Return (unordered, distinct_bases, ordered) for n."""
    u = 0
    distinct = 0
    ordered = 0
    for a, b, s in pairs:
        if s + 2 > n:
            break
        lst = by_sum.get(n - s)
        if not lst:
            continue
        for c, d in lst:
            if b <= c:
                u += 1
                ordered += weight4(a, b, c, d)
                if a < b < c < d:
                    distinct += 1
    return u, distinct, ordered

# ======================================================================
# checks
# ======================================================================
print("verify.py: start")

# --- files exist ---
for path in [REC_PATH, CAND_PATH, CAND10_PATH, PRIOR_CAND_PATH,
             DENSE_HIST_PATH, DENSE_LOG_PATH,
             P("results", "frontier_2026-12-25.txt"),
             P("results", "census_1e11_hist_5e8.txt"),
             P("results", "census_1e11_hist_1e9.txt"),
             P("results", "census_1e11_hist_1e10.txt"),
             P("results", "census_1e11_histogram.txt"),
             P("results", "prior_census_1e10.log")]:
    check(os.path.isfile(path), "missing file " + path)

rec = parse_records(REC_PATH)
hdr = rec["header"]
fin = rec["final"]
print("parsed records: header N=%d amax=%d quadruples=%d chunks=%d" % hdr)
check(hdr[0] == 100000000000, "N is not 10^11")
check(hdr[1] == 562, "amax is not 562")
N = hdr[0]
quad = hdr[2]
check(hdr[3] == (quad + 12000000 - 1) // 12000000, "chunk count mismatch")
check(fin["N"] == N, "FINAL N mismatch")
check(fin["checks_ok"] == 1, "FINAL checks_ok != 1")
check(fin["quadruples"] == quad == fin["entries"], "FINAL entries/quadruples mismatch")
check(fin["max_u"] == fin["best_unordered"], "max_u != best_unordered")
check(parse_hist_file(P("results", "census_1e11_histogram.txt")) == rec["hist"],
      "clean histogram file != HIST entries in records file")
hs, hw = hist_stats(rec["hist"])
check(hs == fin["distinct"] == fin["hist_sum_distinct"], "hist sum != distinct")
check(hw == fin["entries"] == fin["hist_weighted_entries"], "weighted hist != entries")
print("histogram identities ok: distinct=%d entries=%d ordered=%d max_u=%d best_ordered=%d"
      % (fin["distinct"], fin["entries"], fin["ordered"], fin["best_unordered"], fin["best_ordered"]))

# --- independent total counts at 5e8, 1e10, 1e11 ---
print("independent pair-Fenwick total counts...")
for M, expected in [(500000000, rec["checkpoints"]["5e8"]["entries"]),
                    (10000000000, 284502727),
                    (100000000000, quad)]:
    t = time.time()
    got = count_total_quadruples(M)
    check(got == expected, "pair-Fenwick total at %d: got %d expected %d" % (M, got, expected))
    print("  N=%d total=%d ok (%.2fs)" % (M, got, time.time() - t))

# --- dense 5e8 independent program ---
dense_log = open(DENSE_LOG_PATH, encoding="utf-8").read()
m = re.search(r"M=(\d+) amax=(\d+) pairs=(\d+) quadruples=(\d+) entries=(\d+) "
              r"distinct=(\d+) ordered=(\d+) best_unordered=(\d+) best_n=(\d+) "
              r"hist_sum=(\d+) weighted=(\d+)", dense_log)
check(m is not None, "dense log summary line not found")
dl = [int(x) for x in m.groups()]
dM, damax, dpairs, dquad, dentries, ddistinct, dordered, dbestu, dbestn, dhsum, dweight = dl
check(dM == 500000000, "dense M mismatch")
check(dquad == dentries == dweight and ddistinct == dhsum,
      "dense internal sums fail")
dhist = {}
for line in dense_log.splitlines():
    mm = re.match(r"HIST (\d+) (\d+)$", line)
    if mm:
        dhist[int(mm.group(1))] = int(mm.group(2))
check(dhist == parse_hist_file(DENSE_HIST_PATH), "dense hist file vs log mismatch")
cp5 = rec["checkpoints"]["5e8"]
check(parse_hist_file(P("results", "census_1e11_hist_5e8.txt")) == dhist,
      "main 5e8 histogram != dense histogram")
check(cp5["distinct"] == ddistinct, "5e8 distinct mismatch")
check(cp5["entries"] == dentries == dquad, "5e8 entries mismatch")
check(cp5["ordered"] == dordered, "5e8 ordered total mismatch")
check(cp5["best_u"] == dbestu, "5e8 best unordered mismatch")
print("dense 5e8 check ok: distinct=%d entries=%d ordered=%d best_unordered=%d"
      % (ddistinct, dentries, dordered, dbestu))

# --- checkpoint 1e9 internal check ---
cp9 = rec["checkpoints"]["1e9"]
h9 = parse_hist_file(P("results", "census_1e11_hist_1e9.txt"))
s9, w9 = hist_stats(h9)
check(s9 == cp9["distinct"], "1e9 hist sum != distinct")
check(w9 == cp9["entries"], "1e9 weighted hist != entries")

# --- reproduce the prior verified 1e10 frontier ---
PRIOR_HIST = {1: 212835609, 2: 28263436, 3: 3912080, 4: 649073,
              5: 116709, 6: 26428, 7: 6266, 8: 1848, 9: 529,
              10: 150, 11: 39, 12: 12, 13: 7, 15: 2}
ps, pwgt = hist_stats(PRIOR_HIST)
check(ps == 245812188 and pwgt == 284502727, "prior histogram arithmetic")
cp10 = rec["checkpoints"]["1e10"]
check(parse_hist_file(P("results", "census_1e11_hist_1e10.txt")) == PRIOR_HIST,
      "checkpoint 1e10 histogram != prior published histogram")
check(cp10["distinct"] == 245812188, "1e10 distinct mismatch")
check(cp10["entries"] == 284502727, "1e10 entries mismatch")
check(cp10["best_u"] == 15 and cp10["best_o"] == 360, "1e10 records mismatch")

PRIOR_SHA = "76594c8105d6dda5ecb325792be0e2760bca51017ddb29ae226d91fd6b8e8fe9"
check(sha256_file(PRIOR_CAND_PATH) == PRIOR_SHA, "prior candidate file sha256 mismatch")
prior_lines = open(PRIOR_CAND_PATH, encoding="utf-8").read().splitlines()
our10_lines = open(CAND10_PATH, encoding="utf-8").read().splitlines()
check(our10_lines == prior_lines, "1e10 candidate rows differ from prior published rows")
cand10 = parse_candidates(CAND10_PATH)
check(len(cand10) == 2587, "1e10 candidate row count != 2587")
check(sum(1 for _, u, _ in cand10 if u == 15) == 2, "1e10 u=15 count != 2")
check([n for n, u, _ in cand10 if u == 15] == [5645172978, 9237977154],
      "1e10 u=15 values wrong")
check(max(o for _, _, o in cand10) == 360, "1e10 max ordered != 360")
check([n for n, _, o in cand10 if o == 360] == [9237977154],
      "1e10 ordered=360 value wrong")
check(14 not in PRIOR_HIST, "14 appeared in the prior 1e10 histogram?")
PRIOR_FIRST = {1: 4, 2: 259, 3: 16578, 4: 236674, 5: 2147874,
               6: 3847554, 7: 6576339, 8: 13155858, 9: 328118259,
               10: 592417938, 11: 677125218, 12: 1701067683,
               13: 803898018, 15: 5645172978}
for mval, nval in PRIOR_FIRST.items():
    check(rec["first"].get(mval, (None,))[0] == nval,
          "prior first occurrence m=%d mismatch" % mval)
PRIOR_LOG_PATH = P("results", "prior_census_1e10.log")
PRIOR_LOG_SHA = "d3aa9250705ee0d9d526e7cf22fbc2b82783661a437d1db92b216f05e6fd0fb3"
check(sha256_file(PRIOR_LOG_PATH) == PRIOR_LOG_SHA, "prior log sha256 mismatch")
prior_events = []
for line in open(PRIOR_LOG_PATH, encoding="utf-8"):
    line = line.strip()
    m = re.match(r"record unordered (\d+) at n=(\d+) ordered=(\d+)$", line)
    if m:
        prior_events.append(("U", int(m.group(2)), int(m.group(1)), int(m.group(3))))
        continue
    m = re.match(r"record ordered (\d+) at n=(\d+) unordered=(\d+)$", line)
    if m:
        prior_events.append(("O", int(m.group(2)), int(m.group(3)), int(m.group(1))))
our_events_10 = [e for e in rec["records"] if e[1] <= 10000000000]
check(our_events_10 == prior_events,
      "prior record-event sequence differs (ours=%d prior=%d)"
      % (len(our_events_10), len(prior_events)))
print("prior 1e10 frontier reproduced exactly: hist, distinct, entries, 2587 rows, "
      "firsts, %d record events" % len(prior_events))

# --- analyze new census candidates ---
cand = parse_candidates(CAND_PATH)
check(all(cand[i][0] < cand[i+1][0] for i in range(len(cand) - 1)),
      "candidate rows not strictly increasing in n")
best_u = fin["best_unordered"]
best_o = fin["best_ordered"]
max_rows = [(n, u, o) for n, u, o in cand if u == best_u]
check(len(max_rows) == rec["hist"].get(best_u, 0),
      "count of u=best_u rows != histogram[best_u]")
check(len(max_rows) >= 1, "no max unordered row")
ord_rows = [(n, u, o) for n, u, o in cand if o == best_o]
check(len(ord_rows) >= 1, "no max ordered row in candidates")
check(max(o for n, u, o in cand if n <= 10000000000) == 360,
      "prior ordered max lost")
print("new frontier summary: max_unordered=%d attained at %s"
      % (best_u, [n for n, _, _ in max_rows]))
print("  max_ordered=%d attained at %s" % (best_o, [n for n, _, _ in ord_rows]))
check(best_u >= 15 and best_o >= 360, "new census did not reach prior maxima")
missing_m = [m for m in range(1, best_u + 1) if m not in rec["first"]]
print("first exact counts present for m=1..%d; missing m=%s" % (best_u, missing_m))

# --- direct representation verification ---
print("building independent pair-sum index for direct checks...")
t = time.time()
pairs, by_sum = build_pair_sum_index(N)
print("  pairs=%d distinct_pair_sums=%d (%.2fs)"
      % (len(pairs), len(by_sum), time.time() - t))

targets = {}  # n -> expected dict with possible keys u, o
def add_target(n, u=None, o=None, distinct=None):
    d = targets.setdefault(n, {})
    if u is not None:
        check("u" not in d or d["u"] == u, "conflicting expected u at %d" % n)
        d["u"] = u
    if o is not None:
        check("o" not in d or d["o"] == o, "conflicting expected o at %d" % n)
        d["o"] = o
    if distinct is not None:
        d["distinct"] = distinct

for kind, n, u, o in rec["records"]:
    add_target(n, u=u, o=o)
for mval, (n, o) in rec["first"].items():
    add_target(n, u=mval, o=o)
for n, u, o in max_rows + ord_rows:
    add_target(n, u=u, o=o)
for n, u, o in cand10:
    if n in (803898018, 5645172978, 9237977154):
        add_target(n, u=u, o=o)
# deterministic sample of new candidate rows > 1e10
new_rows = [(n, u, o) for n, u, o in cand if n > 10000000000]
if new_rows:
    step = max(1, len(new_rows) // 15)
    for idx in range(0, len(new_rows), step):
        n, u, o = new_rows[idx]
        add_target(n, u=u, o=o)
    for n, u, o in new_rows[-5:]:
        add_target(n, u=u, o=o)
k = 0
distinct_known = {803898018: 13, 5645172978: 14, 9237977154: 15}
for n in sorted(targets):
    exp = targets[n]
    u, dist, o = direct_counts(n, pairs, by_sum)
    check(u == exp["u"], "direct u mismatch at n=%d: got %d expected %d" % (n, u, exp["u"]))
    check(o == exp["o"], "direct o mismatch at n=%d: got %d expected %d" % (n, o, exp["o"]))
    if n in distinct_known:
        check(dist == distinct_known[n],
              "direct distinct-base count mismatch at n=%d: got %d expected %d"
              % (n, dist, distinct_known[n]))
    k += 1
print("directly verified %d distinct n values (all records, firsts, maxima, samples)" % k)

# negative control / perturbation on the largest record
n0 = max_rows[0][0]
um, _, om = direct_counts(n0 - 1, pairs, by_sum)
up, _, op = direct_counts(n0 + 1, pairs, by_sum)
print("negative control: n0-1=%d u=%d o=%d ; n0+1=%d u=%d o=%d (n0 u=%d o=%d)"
      % (n0 - 1, um, om, n0 + 1, up, op, best_u, best_o))
check(not (um == best_u and om == best_o and up == best_u and op == best_o),
      "perturbation control did not change both sides")

# --- frontier snapshot sanity ---
front = open(P("results", "frontier_2026-12-25.txt"), encoding="utf-8").read()
for needle in [
    "qb4529|322|2026-12-22|Frank Luis Villarreal Villón|PARTIAL|PARTIAL",
    "zbiwts|322|2026-12-24|David Balsa|PARTIAL|VERIFIED",
    "NOORIG", "no our ruby", "A025418", "A025456", "A374696",
    "3c8f1faa72c982acfc1222ffc617d658f59b94ed"]:
    check(needle in front, "frontier snapshot missing: " + needle)
print("frontier snapshot sanity ok")

print("verify.py: all checks passed in %.2fs" % elapsed())
print("VERIFY: OK")
