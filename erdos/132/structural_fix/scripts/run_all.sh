#!/bin/sh
# Reproduce every certificate of this directory.
set -e
cd "$(dirname "$0")/.."
mkdir -p results
python3 scripts/reduction.py       > results/reduction.txt
python3 scripts/pairs.py           > results/pairs.txt
python3 scripts/second_distance.py > results/second_distance.txt
python3 scripts/maximal_sets.py    > results/maximal_sets.txt
python3 scripts/twelve_point.py    > results/twelve_point.txt
python3 scripts/sweep_window.py    > results/sweep_window.txt
echo "all certificates written to results/"
