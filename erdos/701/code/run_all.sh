#!/bin/sh
# Reproduce the Erdos #701 verification (from erdos/701/).
set -e
cd "$(dirname "$0")"
g++ -O2 -march=native -fopenmp -o code/finder code/finder.cpp
mkdir -p certs logs
for n in 1 2 3 4 5 6; do
    ./code/finder $n > certs/certs_n$n.txt 2> logs/finder_n$n.log
done
python3 code/exact_small.py
python3 code/verify_certs.py certs --self-test
python3 code/independent_z3.py
python3 code/random_stress.py
sha256sum certs/certs_n*.txt code/*.py code/*.cpp logs/*.log > certs/sha256sums.txt
