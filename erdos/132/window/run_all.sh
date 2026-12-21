#!/bin/sh
# Reproduce the certificate of erdos/132/window (Erdos #132, window n <= 13).
# Requires: python3 (standard library only), gcc with OpenMP, ~16 cores.
# No network access and no external data.
set -e
cd "$(dirname "$0")"
mkdir -p logs

# ---------- Python side: exact counts, profiles, controls ----------
python3 counts.py            > logs/counts.log
python3 profiles.py          > logs/profiles.log
python3 anchored_burnside.py > logs/anchored_burnside.log
python3 selftest.py          > logs/selftest.log
python3 control_nonagon.py   > logs/control_nonagon.log

# ---------- exact C engine ----------
gcc -O3 -march=native -fopenmp -o lensc lensc.c
gcc -O3 -march=native -fopenmp -DHP=0 -o lensc_nohp lensc.c
python3 write_cases.py       > logs/write_cases.log

# orbit representatives = exact gauge classes (checked against Burnside)
./lensc dedup 2 cases_k3.txt orbits_k3.txt
./lensc dedup 3 cases_k4.txt orbits_k4.txt
./lensc dedup 4 cases_k5.txt orbits_k5.txt

# validation: k = 3 and k = 4 reproduce the Python certificates node for node
./lensc search cases_k3.txt 2 7 7 200000 40 1 -1 16 0
./lensc search cases_k4.txt 3 9 9 9 200000 40 1 -1 16 0
# planted positive controls (they must survive)
./lensc search control_glued.txt   1 5 100000 40 1 -1 1 0
./lensc search control_octagon.txt 3 8 8 8 200000 24 0 3 1 0

# ---------- (10,5): the full exact sweep ----------
# both runs end with undecided cases (boundary degeneracies), hence set +e
set +e
./lensc_nohp search orbits_k5.txt 4 11 11 11 11 200000 40 1 -1 16 0 > logs/full_k5.log 2>&1
./lensc     search orbits_k5.txt 4 11 11 11 11 200000 40 1 -1 16 0 > logs/full_k5_hp.log 2>&1
set -e

echo "done; see logs/ and README.md"
