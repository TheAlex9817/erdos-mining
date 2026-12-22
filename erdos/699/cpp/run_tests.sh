#!/usr/bin/env bash
# Tests for the exact C++ port of the #699 sweep.
# From anywhere:  bash erdos/699/cpp/run_tests.sh
# Every check is exact and deterministic; exit code 0 iff all pass.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p build logs
exec > >(tee logs/tests.log) 2>&1

CXX=${CXX:-g++}
echo "== build ($($CXX --version | head -1)) =="
$CXX -O3 -std=c++17 -pthread -o build/search699 search699.cpp
BIN=./build/search699

echo
echo "== 1. selftest: valuation identity, SHA-256 vectors, bignum, controls =="
$BIN --selftest

echo
echo "== 2. exact reproduction of the Python rows digests and counters =="
$BIN --J 100 --rows > logs/cy_sweep_J100_ge.json
$BIN --J 200 --rows > logs/cy_sweep_J200_ge.json
$BIN --J 500 --rows > logs/cy_sweep_J500_ge.json
$BIN --J 100 --variant gt --rows > logs/cy_cross_J100_gt.json
$BIN --J 100 --mult 2 --rows > logs/cy_sweep_J100_mult2_ge.json
$BIN --J 100 --mult 3 --rows > logs/cy_sweep_J100_mult3_ge.json
python3 compare_digest.py logs/cy_sweep_J100_ge.json ../out/sweep_J100_ge.json
python3 compare_digest.py logs/cy_sweep_J200_ge.json ../out/sweep_J200_ge.json
python3 compare_digest.py logs/cy_sweep_J500_ge.json ../out/sweep_J500_ge.json
python3 compare_digest.py logs/cy_cross_J100_gt.json ../out/cross_J100_gt.json
python3 compare_digest.py logs/cy_sweep_J100_mult2_ge.json ../out/sweep_J100_mult2_ge.json
python3 compare_digest.py logs/cy_sweep_J100_mult3_ge.json ../out/sweep_J100_mult3_ge.json

echo
echo "== 3. p>i control: exactly the four known counterexamples (j <= 100) =="
python3 check_gt_control.py

echo
echo "== 4. filters vs brute force (no P/S/I), J = 20, 50, 100 =="
$BIN --J 20 --variant gt --no-filters > logs/cy_J20_gt_brute.json
$BIN --J 20 --variant gt > logs/cy_J20_gt.json
python3 compare_json.py logs/cy_J20_gt_brute.json logs/cy_J20_gt.json
$BIN --J 50 --no-filters > logs/cy_J50_ge_brute.json
$BIN --J 50 --variant gt --no-filters > logs/cy_J50_gt_brute.json
python3 compare_json.py logs/cy_J50_ge_brute.json ../out/cross_J50_ge_brute.json
python3 compare_json.py logs/cy_J50_gt_brute.json ../out/cross_J50_gt_brute.json
$BIN --J 100 --no-filters > logs/cy_J100_ge_brute.json
$BIN --J 100 --variant gt --no-filters > logs/cy_J100_gt_brute.json
python3 compare_json.py logs/cy_J100_ge_brute.json ../out/cross_J100_ge_brute.json
python3 compare_json.py logs/cy_J100_gt_brute.json ../out/cross_J100_gt_brute.json

echo
echo "== 5. decide() vs the original Python decide(), 400 random triples =="
python3 check_decide.py

echo
echo "== 6. literal domain i<j<=n: (4,1,4) first, (10,6,7) with g=30 =="
$BIN --literal-scan 30 > logs/cy_literal30.txt
head -1 logs/cy_literal30.txt | grep -q 'first: (4,1,4) g=1'
grep -q 'cex (10,6,7) g=30' logs/cy_literal30.txt
echo "OK   $(head -1 logs/cy_literal30.txt); (10,6,7) g=30 present"
tail -1 logs/cy_literal30.txt

echo
echo "== 7. exhaustive audit with full factorization, j <= 16 =="
$BIN --audit 16

echo
echo "== 8. determinism: 4 threads == 1 thread (J = 200) =="
$BIN --J 200 --threads 4 > logs/cy_sweep_J200_ge_t4.json
python3 compare_digest.py logs/cy_sweep_J200_ge_t4.json logs/cy_sweep_J200_ge.json

echo
echo "== 9. range checkpointing: split [4,10000] in two ranges, merge =="
$BIN --J 100 --n-lo 4 --n-hi 5000 --state-out logs/state_a.txt > /dev/null
$BIN --J 100 --n-lo 5001 --n-hi 10000 --state-out logs/state_b.txt > /dev/null
$BIN --J 100 --n-lo 10001 --n-hi 10000 --state-in logs/state_a.txt \
    --state-in logs/state_b.txt > logs/cy_sweep_J100_merged.json
python3 compare_digest.py logs/cy_sweep_J100_merged.json ../out/sweep_J100_ge.json

echo
echo "== 10. main run J = 1000 (the Python artifact took 507.74 s) =="
$BIN --J 1000 --rows --threads 4 > logs/cy_sweep_J1000_ge.json
python3 compare_digest.py logs/cy_sweep_J1000_ge.json ../out/sweep_J1000_ge.json

if [ "${RUN_J2000:-0}" = "1" ]; then
    echo
    echo "== 11. optional J = 2000 (no Python reference) =="
    $BIN --J 2000 --rows --threads 4 > logs/cy_sweep_J2000_ge.json
    python3 -c 'import json; d = json.load(open("logs/cy_sweep_J2000_ge.json")); print("J=2000", d["counterexample_count"], "counterexamples,", d["elapsed_s"], "s, digest", d["rows_digest_sha256"])'
fi

echo
echo "ALL TESTS PASSED"
