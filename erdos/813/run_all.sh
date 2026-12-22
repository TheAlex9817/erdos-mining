#!/bin/sh
# Reproducible certificate for the K4-free case of Erdos #813 (h(18)).
# Everything runs inside erdos/813/; nothing is written outside it.
# Usage: sh run_all.sh
set -e
cd "$(dirname "$0")"

gcc -O2 -o search813 search813.c
gcc -O2 -o brute brute.c

echo "== 1. validate search813 against independent brute force =="
echo -n "brute   n=6 k=5: "; ./brute 6 5
echo -n "search  n=6 k=5: "; ./search813 6 5 4 0 | tail -1
echo -n "brute   n=7 k=5: "; ./brute 7 5
echo -n "search  n=7 k=5: "; ./search813 7 5 4 0 | tail -1
echo -n "brute   n=7 k=6: "; ./brute 7 6
echo -n "search  n=7 k=6: "; ./search813 7 6 5 0 | tail -1
echo -n "search  n=7 k=7: "; ./search813 7 7 6 0 1 | head -1   # h(7)=3 control (Lean statement)

echo "== 2. B6 = 9: K4-free and every 6-set triangular implies at most 9 vertices =="
echo -n "n=9 exists:   "; ./search813 9 6 5 0 1 | head -1
echo -n "n=10 none:    "; ./search813 10 6 5 0 | tail -1
echo "n=10 with sym=1 (vertex 0 of maximum degree), one run per Delta:"
for a in 0 1 2 3 4 5; do ./search813 10 6 $a 1 1 | tail -1; done

echo "== 3. independent z3 check of the same statement (no degree cap) =="
python3 z3_gen.py 10 4 6 600000

echo "== 4. main statement (K4-free, n=18, k=7): the proof is in INFORME813.md =="
echo "Delta <= 6 and |V\\N[v]| = 17-deg(v) <= B6 = 9 cannot hold together."
echo "Direct exhaustive search (takes minutes, optional):"
echo "  ./search813 18 7 6 1 1 3600"
