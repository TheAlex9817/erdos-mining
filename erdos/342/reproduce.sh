#!/usr/bin/env bash
# Full reproduction of the X=10^8 Ulam gap census and its independent checks.
# Estimated runtime: ~13 minutes total on 1 thread (515 s generation + 221 s audit + ~60 s checks).
set -euo pipefail
cd "$(dirname "$0")"
bash code/build.sh 2>&1 | tee logs/build.log
nice -n 10 ./code/ulam_fast 100000000 results/run_1e8 2> logs/run_1e8.log
nice -n 10 ./code/audit 100000000 > logs/audit_1e8.txt 2> logs/audit_1e8.log
./code/ulam_fast 3000000 results/prefix_3e6 --full
./verify 3000000 results/prefix_3e6.ulam results/prefix_3e6.gaps results/prefix_3e6.gap2 \
  | tee logs/direct_3e6.log
python3 verify.py | tee logs/verify.log
python3 - <<'PY'
g2 = [int(l.split()[1]) for l in open('results/run_1e8.gap2')]
with open('results/A400867_extended.txt', 'w') as f:
    f.write('# Extended A400867: k <= 99999998 with k and k+2 both Ulam numbers\n')
    for i, k in enumerate([1, 2] + g2, 1):
        f.write('%d %d\n' % (i, k))
PY
sha256sum $(find . -type f ! -name manifest.sha256 | sort) > manifest.sha256
echo "REPRODUCTION COMPLETE"
