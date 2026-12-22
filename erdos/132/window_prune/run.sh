#!/bin/sh
# Erdős #132 / window_prune: exact interval-narrowing prune for the lens engine.
# Rebuilds every engine from lensc_base.c (= window_close/lensc3.c) by textual
# patches and reproduces all measurements of README.md.  No network, no /tmp.
set -e
cd "$(dirname "$0")"
mkdir -p logs

echo "== build =="
python3 patch1.py          # lensc_base.c -> lensc4.c   (NARROW, CIRC2)
python3 patch4.py          # fix narrow_pass: extra class [D,D], forbid_unit=0
python3 patch2.py          # lensc4.c -> lensc5.c       (PENT, CLQ3)
gcc -O3 -march=native -fopenmp -o lensc_base lensc_base.c
gcc -O3 -march=native -fopenmp -o l4_none lensc4.c
gcc -O3 -march=native -fopenmp -DNARROW -o l4_nar lensc4.c
gcc -O3 -march=native -fopenmp -DNARROW -DCIRC2 -o l4_both lensc4.c
gcc -O3 -march=native -fopenmp -DNARROW -DPENT -o l5_np lensc5.c
gcc -O3 -march=native -fopenmp -DNARROW -DPENT -DCLQ3 -o l5_all lensc5.c

echo "== validation controls (SURVIVOR lines expected; exit code 2) =="
( ./l4_nar search ../window/control_glued.txt 1 5 100000 40 1 -1 1 0 || true ) | tee logs/control_glued.log
( ./l4_nar search ../window/control_octagon.txt 3 8 8 8 200000 24 0 3 1 0 || true ) | tee logs/control_octagon.log
( ./l4_nar search ../window/cases_k3.txt 2 7 7 200000 40 1 -1 16 0 || true ) | tee logs/k3_full.log
( ./l4_nar search ../window/cases_k4.txt 3 9 9 9 200000 40 1 -1 16 0 || true ) | tee logs/k4_full.log
( ./l4_nar search ../window_close/cases_undecided.txt 4 11 11 11 11 20000000 40 1 -1 16 0 || true ) | tee logs/k5_128_narrow.log

echo "== (12,6) samples =="
python3 gensample.py
./lensc_base dedup 5 rand5000.txt orbits_rand5000.txt
python3 -c "import random; ls=open('orbits_rand5000.txt').read().splitlines(); random.Random(7).shuffle(ls); open('sample300.txt','w').write('\n'.join(ls[:300])+'\n')"
./lensc_base search cases_k6_random.txt 5 13 13 13 13 13 200000 40 1 -1 16 0 | tee logs/sample50_base.log
./l4_nar    search cases_k6_random.txt 5 13 13 13 13 13 200000 40 1 -1 16 0 | tee logs/sample50_narrow.log
./lensc_base search sample300.txt 5 13 13 13 13 13 200000 40 1 -1 16 0 | tee logs/sample300_base.log
./l4_nar    search sample300.txt 5 13 13 13 13 13 200000 40 1 -1 16 0 | tee logs/sample300_narrow.log
./l5_all    search sample300.txt 5 13 13 13 13 13 200000 40 1 -1 16 0 | tee logs/sample300_all.log

echo "== a degenerate-corner orbit (case298.txt, stored) =="
( ./lensc_base search case298.txt 5 13 13 13 13 13 2000000 52 1 -1 1 0 || true ) | tee logs/case298_base_eps52.log
( ./l4_nar   search case298.txt 5 13 13 13 13 13 2000000 52 1 -1 1 0 || true ) | tee logs/case298_narrow_eps52.log
( ./l5_all   search case298.txt 5 13 13 13 13 13 2000000 52 1 -1 1 0 || true ) | tee logs/case298_all.log
echo "== done =="
