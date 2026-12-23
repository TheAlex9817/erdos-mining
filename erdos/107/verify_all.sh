#!/usr/bin/env bash
# Reproduce the certificates and checks of erdos/107.
# Run from anywhere; paths are resolved relative to this script.
# Needs only python3 and the vendored tools in erdos/tools/bin.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$HERE"

echo "== exact self-tests"
cd src
python3 selftest.py
cd ..

echo "== regenerate every CNF (small instances only; n33 is 1 GB)"
cd src
python3 erdos107.py --n 8  --k 5 --out ../cnf/n8_k5.cnf
python3 erdos107.py --n 9  --k 5 --out ../cnf/n9_k5.cnf
python3 erdos107.py --n 16 --k 6 --out ../cnf/n16_k6.cnf
python3 erdos107.py --n 17 --k 6 --out ../cnf/n17_k6.cnf
python3 erdos107.py --n 16 --k 7 --no-a-cap 4 --no-b-cup 7 --out ../cnf/n16_k7_c4_C7.cnf
python3 erdos107.py --n 17 --k 7 --no-a-cap 4 --no-b-cup 7 --out ../cnf/n17_k7_c4_C7.cnf
python3 extend32.py --base 31 --out ../cnf/ext31.cnf
python3 extend32.py --base 32 --out ../cnf/ext32.cnf
cd ..

echo "== CNF hashes"
sha256sum cnf/*.cnf

echo "== certified UNSAT pipelines (CaDiCaL -> DRAT -> drat-trim -> LRAT -> cake_lpr)"
../tools/sat.sh certify cnf/n9_k5.cnf certs/n9_k5
../tools/sat.sh certify cnf/n17_k7_c4_C7.cnf certs/n17_k7_c4_C7
../tools/sat.sh certify cnf/ext32.cnf certs/ext32

echo "== SAT model revalidation (needs the committed solver logs)"
cd src
python3 check_model.py ../cnf/n8_k5.cnf ../logs/n8_k5.solver.log --n 8 --k 5 --scan-kmax 5
python3 check_model.py ../cnf/n16_k6.cnf ../logs/n16_k6.solver.log --n 16 --k 6 --scan-kmax 6
python3 check_model.py ../cnf/n16_k7_c4_C7.cnf ../logs/n16_k7_c4_C7.solver.log --n 16 --k 7 --scan-kmax 6 --no-a-cap 4 --no-b-cup 7
python3 extend32.py --base 31 --out ../cnf/ext31.cnf --validate ../logs/ext31.solver.log
echo "ALL REPRODUCED"
