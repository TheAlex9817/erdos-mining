#!/usr/bin/env bash
# Reproduce every exact computation in this directory (Erdos problem 723).
#
# Requirements: g++ (C++17), python3 (standard library only).
# Runtime: census < 1 s; planes q <= 128 about 25 s; Python verification of
# the planes a few minutes.
set -euo pipefail
cd "$(dirname "$0")"

CXX=${CXX:-g++}
BIN="${TMPDIR:-/tmp}/probe723.$$"
trap 'rm -f "$BIN"' EXIT

$CXX -O2 -std=c++17 -o "$BIN" code/probe723.cpp

mkdir -p certificates logs

# 1. Census of orders 2..10000.
"$BIN" census 10000 > certificates/census_10000.csv 2> logs/census_10000.log
cat logs/census_10000.log

# 2. Desarguesian plane certificates for every prime power q <= 128.
"$BIN" planes 128 > certificates/planes_q128.txt 2> logs/planes_q128.log
cat logs/planes_q128.log

# 3. Independent Python verification of both certificates.
python3 code/verify723.py census certificates/census_10000.csv | tee logs/verify_census.log
python3 code/verify723.py planes certificates/planes_q128.txt --full-max 128 | tee logs/verify_planes.log

# 3. Exact independent certificate for the multiplier-orbit exclusion of a
#    cyclic plane of order 12 (modulo the First Multiplier Theorem).
python3 code/cyclic_multiplier.py > certificates/cyclic_multiplier_2_16.txt 2>&1

# 4. Hashes of the evidence.
sha256sum README.md body.txt links.txt run_all.sh \
    code/probe723.cpp code/verify723.py code/cyclic_multiplier.py \
    certificates/census_10000.csv certificates/planes_q128.txt \
    certificates/cyclic_multiplier_2_16.txt \
    logs/census_10000.log logs/planes_q128.log \
    logs/verify_census.log logs/verify_planes.log > hashes.txt
cat hashes.txt
