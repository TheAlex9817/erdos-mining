#!/bin/sh
# Reproduce every exact computation of this directory.
# Usage: sh scripts/run_all.sh     (from erdos/132/second_distance)
set -e
cd "$(dirname "$0")/.."
python3 scripts/controls.py          | tee results/controls.txt
python3 scripts/closure.py           | tee results/closure.txt
python3 scripts/relaxed_closure.py    | tee results/relaxed_closure.txt
python3 scripts/polygons.py          | tee results/polygons.txt
python3 scripts/families.py          | tee results/families.txt
python3 scripts/h2_all_n.py            | tee results/h2_all_n.txt
python3 scripts/h2_k23.py 6 2,3       | tee results/h2_k23_n6.txt
python3 scripts/h2_k23.py 7 2,3 3000000 | tee results/h2_k23_n7.txt
