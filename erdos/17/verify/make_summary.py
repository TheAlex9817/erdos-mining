#!/usr/bin/env python3
"""Compute exact summary statistics and SHA-256 fingerprints for the 10^9 census.

Computes all cluster-prime statistics from the included complete cluster list.
The full noncluster list and the full 16.6M-line witness-record list are omitted
from the repository due to GitHub file-size limits; their exact aggregate counts
are in checkpoints.csv and their full-list SHA-256 fingerprints and record
extremes recorded from the full run are embedded below and in summary.txt.
They are reproducible with code/cluster_fast.cpp (44.7 s).
"""
import bisect, csv, hashlib, struct, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, "results")

cl = [int(x) for x in open(os.path.join(RES, "cluster_primes.txt"))]
cp = {}
with open(os.path.join(RES, "checkpoints.csv")) as f:
    for row in csv.DictReader(f):
        cp[int(row["X"])] = row
wfirst = [tuple(map(int, l.split())) for l in open(os.path.join(RES, "witness_records_first1000.txt"))]
wlast = [tuple(map(int, l.split())) for l in open(os.path.join(RES, "witness_records_last1000.txt"))]

# Exact values recorded from the full 10^9 run (full raw files omitted from git).
NC_TOTAL = 49787726
NC_NEW = 49777726
NC_SHA = "bd26360d5177322f00664c04b13399d232c66148e452ff0cefa147326348b039"
NC_NEW_SHA = "782d02450d138aa8714e1853581872832999cccfd4b21c7d4b6473343b3cb87c"
RECORDS = 16601602
MAX_Q2_REC = 1481
MAX_Q2_N = 916861118

def fp(seq):
    return hashlib.sha256(struct.pack("<%dQ" % len(seq), *seq)).hexdigest()

cl8 = [p for p in cl if p <= 10**8]
clnew = [p for p in cl if p > 10**8]
assert len(cl) == 1059807 and len(cl8) == 202208 and len(clnew) == 857599
assert fp(cl) == "89312608795afb662ea7841cf3d12ab04598da616576fba8144ea90643e0275d"
assert fp(cl8) == "41c46f29d4a26a62101597e6e9be03fca7bb3383017be871d9aac0053f6a6e9d"
assert fp(clnew) == "da78964e96f8f694a389963918e3510f4d0f4a3b39869f706a2cf99de3083537"
assert int(cp[10**9]["cluster"]) == len(cl)
assert int(cp[10**9]["noncluster"]) == NC_TOTAL
assert int(cp[10**9]["pi_odd"]) == len(cl) + NC_TOTAL

lines = []
lines.append("Erdos problem #17 (cluster primes): exact census through 10^9 - 1")
lines.append("Definition: odd prime p is cluster iff every even positive n <= p-3 equals q1-q2 with odd primes q2<q1<=p.")
lines.append("")
lines.append("X = 999999999 (all odd integers <= X tested; prime set audited by Miller-Rabin)")
lines.append("pi(X) (odd primes <= X) = %d" % (len(cl) + NC_TOTAL))
lines.append("cluster primes <= X       = %d" % len(cl))
lines.append("noncluster odd primes <= X = %d  [full list omitted; SHA-256 below]" % NC_TOTAL)
lines.append("cluster primes in (10^6, 10^9) = %d  [explicit list frontier was 10^6]" % (len(cl) - 8287))
lines.append("cluster primes in (10^8, 10^9) = %d  [prior full list/fingerprint frontier was 10^8]" % len(clnew))
lines.append("noncluster primes beyond A038133 b-file (129737) = %d" % NC_NEW)
lines.append("")
lines.append("Decade counts of cluster primes [10^(k-1), 10^k):")
for k in range(1, 10):
    a = bisect.bisect_left(cl, 10**(k-1))
    b = bisect.bisect_left(cl, 10**k)
    lines.append("  [10^%d,10^%d): %d" % (k-1, k, b - a))
lines.append("")
lines.append("Checkpoints (exact counts <= 10^k):")
for k in range(1, 10):
    x = 10**k
    lines.append("  10^%d: cluster=%d noncluster=%s" %
                 (k, bisect.bisect_left(cl, x), cp[x]["noncluster"]))
lines.append("")
lines.append("SHA-256 fingerprints (ascending values packed as little-endian uint64):")
lines.append("  cluster <= 10^9:               " + fp(cl))
lines.append("  cluster in (10^8, 10^9):      " + fp(clnew))
lines.append("  cluster <= 10^8 (cross-check): " + fp(cl8) +
             "  [matches erdosproblemaday.com/report/17]")
lines.append("  noncluster <= 10^9:           " + NC_SHA + "  [full list omitted from git]")
lines.append("  noncluster > 129737:          " + NC_NEW_SHA + "  [full list omitted from git]")
lines.append("")
gaps = [(cl[i] - cl[i-1], cl[i-1], cl[i]) for i in range(1, len(cl))]
g = max(gaps)
lines.append("Largest gap between consecutive cluster primes <= 10^9: %d (%d -> %d)" % (g[0], g[1], g[2]))
lines.append("Greatest cluster prime < 10^9: %d" % cl[-1])
lines.append("Least cluster prime > 10^8: %d" % cl[bisect.bisect_right(cl, 10**8)])
lines.append("First 10 cluster primes > 10^8: " + ", ".join(map(str, clnew[:10])))
lines.append("")
lines.append("Minimal prime-difference witness records (full 16.6M-line list omitted from git):")
lines.append("  g(n) = min{q1 prime: q1 and q1-n odd primes}; record new maxima of g(n) for even n <= 10^9-3.")
lines.append("  number of records = %d" % RECORDS)
lines.append("  first records (n, g(n), q2): " + ", ".join("(%d,%d,%d)" % r for r in wfirst[:5]))
lines.append("  last records (n, g(n), q2):  " + ", ".join("(%d,%d,%d)" % r for r in wlast[-5:]))
lines.append("  largest smaller-prime q2 among all records: %d at n=%d" % (MAX_Q2_REC, MAX_Q2_N))

out = os.path.join(RES, "summary.txt")
with open(out, "w") as f:
    f.write("\n".join(lines) + "\n")
print("\n".join(lines))
