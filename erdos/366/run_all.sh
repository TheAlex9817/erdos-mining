#!/bin/sh
# Reproduce the Erdos #366 sweep results (no network, no extra deps).
set -eu
cd "$(dirname "$0")"

# 1. Exact reference implementation (Python 3, stdlib only).
python3 sweep.py 10000000000 1000000000000

# 2. Fast exact 64-bit implementation.
gcc -O2 -std=c11 -Wall -Wextra -o sweep sweep.c

# 3. Predicates vs smallest-prime-factor sieve, all x <= 10^7.
./sweep check 10000000

# 4. Cross-checks: same ranges through both directions.
./sweep A 10000000000
./sweep A 1000000000000
./sweep B 1000000000000

# 5. Main exhaustive sweep (3-full m <= N, test m-1 for 2-full).
./sweep B 1000000000000000000 | tee sweep_B_1e18.log
# Optional, much slower (minutes): ./sweep B 10000000000000000000

# 6. Independent certification of the documented control pairs.
python3 verify.py
