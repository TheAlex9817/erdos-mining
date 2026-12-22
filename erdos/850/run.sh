#!/bin/sh
# Reproduce the Erdos #850 exact search.
# Usage: ./run.sh [N]     (default N = 400000000; needs about 8N bytes of RAM)
set -eu
N=${1:-400000000}
CC=${CC:-gcc}
$CC -O2 -march=native -Wall -Wextra -o erdos850 erdos850.c
echo "=== self-test (controls) ==="
./erdos850 --selftest
echo "=== known k=1 pairs must match at offsets 0,1 and fail at offset 2 ==="
./erdos850 --verify 75 1215 || true
./erdos850 --verify 14 224 || true
echo "=== exact search N=$N ==="
/usr/bin/time -v ./erdos850 "$N" 2> "time_$N.txt" | tee "run_$N.log"
grep -E 'Maximum resident|Elapsed' "time_$N.txt"
echo "=== independent Python brute force N=2000000 ==="
python3 brute_check.py 2000000 | tee py2m.txt
echo "=== cross-check C vs Python collision lists (N=2000000) ==="
./erdos850 2000000 | grep '^COLLISION' | sort > c_pairs.txt || true
grep '^COLLISION' py2m.txt | sort > py_pairs.txt || true
diff -u c_pairs.txt py_pairs.txt && echo CROSSCHECK_OK
