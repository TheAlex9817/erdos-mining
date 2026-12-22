#!/bin/sh
# Reproduce every exact number of this directory (about one minute).
set -e
cd "$(dirname "$0")/.."
mkdir -p results
python3 scripts/window.py   > results/window.txt
python3 scripts/families.py > results/families.txt
python3 scripts/convex.py 10 4 2000 > results/convex.txt
python3 scripts/subsets.py  > results/subsets.txt
echo "CERTIFICATE OK"
