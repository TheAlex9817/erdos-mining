#!/usr/bin/env bash
# Reproduce the exact Erdős #451 / A386620 computation.
set -euo pipefail
cd /home/alexis/Documentos/git/General/erdos/451
g++ -O3 -std=c++20 -march=native -o code/solver code/solver.cpp
g++ -O3 -std=c++20 -march=native -o code/heur code/heur.cpp
python3 verify.py
echo "--- calibration on published terms (first 30) ---"
python3 - <<'EOF'
import subprocess, math
vals = {}
for line in open('results/b386620.txt'):
    n, v = map(int, line.split()); vals[n] = v
def isprime(x): return x >= 2 and all(x % d for d in range(2, math.isqrt(x)+1))
for n in range(1, 31):
    floor = 2*n
    if n > 1 and not isprime(n): floor = max(floor, vals[n-1]-1)
    out = subprocess.check_output(['code/solver', str(n), str(floor), str(vals[n]+1)], text=True).split()
    assert int(out[0]) == vals[n], (n, out, vals[n])
print('CALIBRATION_OK n=1..30')
EOF
echo "--- target search ---"
python3 code/parallel_search.py 210 19651152506874274343 1000000000000000000000 2 logs
