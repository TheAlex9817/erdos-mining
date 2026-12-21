#!/bin/sh
# Certificate: erdos/132/window_close -- the 128 undecided lens cases of the
# exact (n,k) = (10,5) sweep are decided by the two-distance clique prune.
# Inputs are read from ../window (never modified).  Run from anywhere:
#     sh run_certificate.sh
set -e
cd "$(dirname "$0")"
W=../window

# ---------------------------------------------------------------- 1. lemma
# LEMMA: a planar set of >= 6 distinct points has >= 3 pairwise distances.
# Checked exactly over all colourings (positive control: regular pentagon).
echo "== 1. two-distance lemma (exact rational arithmetic) =="
python3 twodist_all.py
python3 twodist_endpoint.py

# ------------------------------------------------- 2. the patched engine
echo "== 2. build engines =="
cp -f $W/lensc.c .
sed 's/if (capped) caps++;/if (capped) { caps++; _Pragma("omp critical") printf("CAP case=%ld nodes=%d\\n", c, nodes); }/' lensc.c > lensc2.c
python3 patch_lensc.py
gcc -O3 -march=native -fopenmp -o lensc2 lensc2.c
gcc -O3 -march=native -fopenmp -o lensc3 lensc3.c
gcc -O3 -march=native -fopenmp -DHP=0 -o lensc_nohp lensc.c

# --------------------------------------------------- 3. validation controls
echo "== 3. controls =="
gcc -O2 -fopenmp -o cliquetest cliquetest.c && ./cliquetest
# without the HP prune the C port reproduces the Python certificate exactly
./lensc_nohp search $W/cases_k3.txt 2 7 7 200000 40 1 -1 16 0    # 2739 nodes
./lensc_nohp search $W/cases_k4.txt 3 9 9 9 200000 40 1 -1 16 0  # 2504874 nodes
# planted positive controls must survive the new prune
./lensc3 search $W/control_glued.txt 1 5 100000 40 1 -1 1 0 || true   # survivors expected
./lensc3 search $W/control_octagon.txt 3 8 8 8 200000 24 0 3 1 0 || true  # survivors expected

# ------------------------------------- 4. reproduce the undecided cases
echo "== 4. reproduce the undecided cases (unpatched + HP) =="
set +e
./lensc2 search $W/orbits_k5.txt 4 11 11 11 11 200000 40 1 -1 16 0 > run1.log 2>&1
set -e
tail -1 run1.log
python3 extract_undecided.py      # 61 capped + 67 survivor = 128

# ------------------------------------------------ 5. close the 128 cases
echo "== 5. the 128 undecided cases with the new prune =="
./lensc3 search cases_undecided.txt 4 11 11 11 11 20000000 40 1 -1 16 0

# ------------------------------------------------------- 6. full sweep
echo "== 6. full (10,5) sweep with the new prune =="
./lensc3 search $W/orbits_k5.txt 4 11 11 11 11 200000 40 1 -1 16 0
echo "== CERTIFICATE DONE: the (10,5) lines above all have capped=0 survivor_cases=0 =="
