#!/bin/sh
# Rerun the whole certificate (python3 standard library only).
set -e
cd "$(dirname "$0")/.."
mkdir -p results
python3 scripts/profiles.py > results/profiles.txt
python3 scripts/polygons.py > results/polygons.txt
python3 scripts/bounds.py > results/bounds.txt
python3 scripts/two_distance.py
echo "all certificate scripts passed; outputs in results/"
