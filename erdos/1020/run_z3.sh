#!/bin/sh
cd "$(dirname "$0")"
for n in 13 14 15; do
  echo "===== n=$n ====="
  timeout 3000 python3 emc_z3.py $n 4 3 2400000 1
done
