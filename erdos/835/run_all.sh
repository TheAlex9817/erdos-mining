#!/usr/bin/env bash
# Erdos #835 -- full reproducible pipeline.  Run from erdos/835:  bash run_all.sh
# Exact integer arithmetic and exhaustive searches only; nothing is installed.
set -e
mkdir -p out
python3 src/01_bounds.py        | tee out/01_bounds.log
python3 src/03_k3_k4.py         | tee out/03_k3_k4.log
python3 src/02_w12_all.py       | tee out/02_w12_all.log
python3 src/04e_verify.py       | tee out/04e_verify.log
python3 src/04b_control.py      | tee out/04b_control.log
python3 src/04_ls512.py 2000000 | tee out/04_ls512.log
# Optional slow cross-check: independent exact-cover enumeration of all W_12
# copies in C++ (complete by construction, takes minutes):
#   g++ -O2 -o out/w12_enum src/w12_enum.cpp && ./out/w12_enum
