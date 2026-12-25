#!/usr/bin/env bash
# Independent verification of the finite claim in this package:
#   m = 1199998800 is practical and h(m) = 7; first target needing 7 is 835252549;
#   33596524 targets need 7; full distribution is reproduced by the bitset program.
set -euo pipefail
cd "$(dirname "$0")"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

g++ -O3 -std=c++17 code/cover_bitset.cpp -o "$TMP/cover_bitset"
g++ -O3 -std=c++17 -mavx2 code/verify_bytemincount.cpp -o "$TMP/verify_byte"

out1="$(nice -n 10 "$TMP/cover_bitset" 1199998800 7)"
out2="$(nice -n 10 "$TMP/verify_byte" 1199998800)"
echo "== cover_bitset =="; echo "$out1"
echo "== verify_byte =="; echo "$out2"

echo "$out1" | grep -q "distribution_min_count: 1:1200 2:369971 3:22577177 4:240656150 5:543824500 6:358973278 7:33596524"
echo "$out1" | grep -q "uncovered7(1..cap)=0 first_gap7=-1 last_gap7=-1"
echo "$out1" | grep -q "uncovered6=33596524 first_gap6=835252549 last_gap6=1199998799"
echo "$out2" | grep -q "tau=1200 h=7 first_hardest=835252549 hardest_count=33596524 unreachable=0"

python3 - <<'PY'
m = 1199998800
t = 835252549
terms = [599999400, 199999800, 34285680, 952380, 15120, 168, 1]
assert len(set(terms)) == 7
assert sum(terms) == t
for d in terms:
    assert m % d == 0, d
print("explicit 7-term witness for 835252549: OK")
PY

echo "VERIFICATION PASS"
