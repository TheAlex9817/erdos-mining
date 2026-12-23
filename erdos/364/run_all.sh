#!/bin/sh
# Reproduce the Erdos #364 bounded-search evidence (no network, no extra deps).
set -eu
cd "$(dirname "$0")"

# 1. Build.
gcc -O2 -std=c11 -Wall -Wextra -o search search.c -lm
gcc -O2 -std=c11 -Wall -Wextra -fopenmp -o verify_sieve verify_sieve.c -lm

# 2. Small-range controls: three independent implementations agree
#    (Python definition-level SPF, C definition-level sieve, C a^2 b^3 merge).
python3 verify_small.py 10000000 --runs
./search 10000000 --stream 2>/dev/null | python3 hashstream.py | tail -2
./verify_sieve 10000000 --stream 2>/dev/null | python3 hashstream.py | tail -2
python3 scan_crosscheck.py 1000000000000

# 3. Independent definition-level sieve up to 10^11, hashed.
#    (16 threads, a few minutes.)
mkdir -p pairs_sieve_1e11
./verify_sieve 100000000000 --stream --pairs pairs_sieve_1e11 \
    2> verify_sieve_1e11.log | python3 hashstream.py > hashes_sieve_1e11.txt

# 4. Main exact search up to 10^15, hashed, with pair certificates.
mkdir -p pairs_1e15
./search 1000000000000000 --stream --pairs pairs_1e15 \
    2> search_1e15.log | python3 hashstream.py > hashes_1e15.txt

# 5. Factor certificates and OEIS cross-checks on the 10^15 pairs.
python3 certify.py pairs_1e15 1000000000000000
