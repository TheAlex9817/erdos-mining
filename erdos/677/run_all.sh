#!/usr/bin/env bash
# Reproduce every exact computation in this directory (Erdos problem 677).
#
# Requirements: g++ (C++17, pthread), python3 (standard library only).
# Runtime on 16 cores: about 16 minutes of scans, about 2.5 minutes of
# independent verification.
set -euo pipefail
cd "$(dirname "$0")"

CXX=${CXX:-g++}
THREADS=${THREADS:-16}
BIN="${TMPDIR:-/tmp}/scan677.$$"
trap 'rm -f "$BIN"' EXIT

$CXX -O2 -std=c++17 -pthread -Wall -Wextra -o "$BIN" code/scan677.cpp
mkdir -p certificates logs

$BIN selftest

# 1. Same-length exact scans (one certificate file per k).
$BIN samek --kmin 5 --kmax 16 --N 100000000 --threads "$THREADS" \
    --out certificates --chunk-bits 20 | tee logs/samek_k05-16_N1e8.log
$BIN samek --kmin 17 --kmax 40 --N 10000000 --threads "$THREADS" \
    --out certificates --chunk-bits 20 | tee logs/samek_k17-40_N1e7.log

# 2. Cross-length exact search.
$BIN cross --K 12 --N 10000000 --out certificates \
    | tee logs/cross_K12_N1e7.log

# 3. Deterministic fingerprint probes (verified independently below).
$BIN probe --kmin 5 --kmax 40 --N 100000000 --count 400 --seed 20261223 \
    > logs/probe.txt

# 4. Independent big-integer verification.
python3 code/verify677.py samek --cert-dir certificates --kmin 5 --kmax 16 \
    --N 100000000 --Npy 200000 | tee logs/verify_samek_k05-16_Npy2e5.log
python3 code/verify677.py samek --cert-dir certificates --kmin 17 --kmax 40 \
    --N 10000000 --Npy 50000 | tee logs/verify_samek_k17-40_Npy5e4.log
python3 code/verify677.py cross --cert certificates/cross_K12_N10000000.txt \
    --Npy 3000 --K 12 --N 10000000 | tee logs/verify_cross_K12_Npy3e3.log
python3 code/verify677.py probe --file logs/probe.txt \
    | tee logs/verify_probe.log

# 5. Hashes of the evidence.
sha256sum README.md body.txt links.txt run_all.sh \
    code/scan677.cpp code/verify677.py \
    certificates/*.txt logs/*.log logs/probe.txt \
    prior_work/677.md prior_work/677.json > hashes.txt
cat hashes.txt
