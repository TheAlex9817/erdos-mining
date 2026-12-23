#!/bin/sh
# Exact reproduction of the Erdős #458 range check and its verification.
# Run from 458/code :  sh run.sh
set -eu
CC="${CC:-gcc}"
$CC -O3 -march=native -fopenmp -o check458 check458.c -lm

# 1. full unconditional range check, N = 2^64 - 59 (largest prime below 2^64)
./check458 | tee ../logs/check458_full_2pow64.log

# 2. dump of every prime power in [4, 10^8] for the independent verifier
./check458 100000000 --window 4 100000000 > ../logs/dump_1e8.txt
python3 verify458.py dump ../logs/dump_1e8.txt 100000000 | tee ../logs/verify_dump_1e8.log

# 3. literal definition check of lcm(1..n) up to 10^6
python3 verify458.py literal 1000000 | tee ../logs/verify_literal_1e6.log

# 4. top-range window near 2^64
./check458 --window 18446734073709551557 1000000000000 > ../logs/window_top.txt
python3 verify458.py window ../logs/window_top.txt | tee ../logs/verify_window_top.log

# 5. controls (planted failures, MR vs sieve, pi values, lcm identity)
python3 verify458.py controls | tee ../logs/controls.log

# 6. end-to-end planted failure in the C checker: pretending 11 and 13 are
#    composite must turn the check into a FAIL at the merged gap (7, 17)
./check458 1000000 --drop-primes 11,13 > ../logs/control_drop.log || true
grep -E "group p_k 7 |VERDICT" ../logs/control_drop.log
