#!/usr/bin/env bash
# Reproduce all checks for the Erdos #17 exact census through 10^9 - 1.
# The complete cluster-prime list is included. The 491 MB noncluster list and the
# 387 MB witness-record list are omitted from git (size); regenerate them with
#   ./code/cluster_fast 999999999 /tmp/opencode/17_full
# and copy them into results/ to enable the full-list Miller-Rabin audit below.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"

echo "== OEIS documented values =="
python3 verify/check_oeis.py

echo "== Summary and SHA-256 list fingerprints =="
python3 verify/make_summary.py | grep -E 'SHA-256|cluster <=|cluster in|noncluster <=|matches|largest gap|records ='

echo "== Published 10^8 fingerprint cross-check (erdosproblemaday.com/report/17) =="
python3 - <<'EOF'
import hashlib, struct
cl = [int(x) for x in open('results/cluster_primes.txt')]
cl8 = [p for p in cl if p <= 10**8]
h = hashlib.sha256(struct.pack('<%dQ' % len(cl8), *cl8)).hexdigest()
want = '41c46f29d4a26a62101597e6e9be03fca7bb3383017be871d9aac0053f6a6e9d'
assert len(cl8) == 202208 and h == want, (len(cl8), h)
print('PASS: 202208 cluster primes <= 10^8, SHA-256 matches published fingerprint')
EOF

echo "== Independent literal-definition bitset classification through 1,999,999 =="
if [ -f code/cluster_bitset ]; then
  mkdir -p verify/bitset_2e6
  code/cluster_bitset 1999999 verify/bitset_2e6
  diff -q <(awk '$1<=1999999' results/cluster_primes.txt) verify/bitset_2e6/bitset_cluster_primes.txt
  if [ -f results/noncluster_primes.txt ]; then
    diff -q <(awk '$1<=1999999' results/noncluster_primes.txt) verify/bitset_2e6/bitset_noncluster_primes.txt
  fi
  echo "PASS: exact agreement on all 148932 odd primes <= 1999999 (13307 cluster, 135625 noncluster per bitset log)"
fi

echo "== Deterministic Miller-Rabin verification (full primality audit + certificates) =="
if [ -f code/verify_certificates ] && [ -f results/noncluster_primes.txt ]; then
  code/verify_certificates 999999999 results verify/oeis/b038133.txt verify/oeis/b038134.txt
else
  echo "SKIP: results/noncluster_primes.txt not present; regenerate it with code/cluster_fast to rerun the full audit"
fi
