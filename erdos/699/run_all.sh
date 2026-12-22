#!/bin/sh
# Reproduce erdos/699.  Run from anywhere:  sh erdos/699/run_all.sh
# Runtime ~13 min (the J=1000 sweep is ~8.5 min).  Python 3 stdlib only.
set -e
cd "$(dirname "$0")"
mkdir -p out

# 1. C(j^2+1,i) > C(j,i)^2 (exact big integers) + binomial identity.
python3 src/check_bound.py 1000 > out/check_bound_1000.txt
# 2. Adversarial verification suite V1..V6 (exit code 0 = all pass).
python3 src/verify699.py > out/verify699.txt

# 3. Main exact sweeps: 2 <= i < j <= n/2, j <= J, n <= j^2 (i = 1: Lemma Z).
python3 src/search699.py --J 100  --rows > out/sweep_J100_ge.json
python3 src/search699.py --J 200  --rows > out/sweep_J200_ge.json
python3 src/search699.py --J 500  --rows > out/sweep_J500_ge.json
python3 src/search699.py --J 1000 --rows > out/sweep_J1000_ge.json

# 4. Robustness against the constant of the bound: n <= 2j^2 and n <= 3j^2.
python3 src/search699.py --J 100 --mult 2 --rows > out/sweep_J100_mult2_ge.json
python3 src/search699.py --J 100 --mult 3 --rows > out/sweep_J100_mult3_ge.json

# 5. Filters vs brute force (the gt variant has real counterexamples,
#    e.g. the (28,5,14) of the page).  Only n prime is skipped: p = n
#    trivially divides both binomials.
for v in ge gt; do
  for J in 50 100; do
    python3 src/search699.py --J $J --variant $v > out/cross_J${J}_${v}.json
    python3 src/search699.py --J $J --variant $v --no-filters > out/cross_J${J}_${v}_brute.json
  done
done

# 6. Summary table + hashes.
python3 src/summarize.py > out/RESULTS.txt
rm -f out/sha256.txt; sha256sum src/*.py out/*.json out/*.txt > out/sha256.txt
echo "done: see out/RESULTS.txt"
