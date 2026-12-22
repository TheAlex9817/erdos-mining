#!/bin/sh
# Reproduce the optimized engine from the unmodified reference copy.
#   lensc_ref.c = ../window_prune/lensc5.c  (NARROW + PENT + CLQ3)
set -e
cd "$(dirname "$0")"
python3 patch_opt.py       # reuse of NARROW data, fast exact isqrt, matching, class-mask cliques
python3 patch_muls.py      # 64x64->128 multiplies in isq
python3 patch_opt3.py      # 64-bit comparisons, no poss[] fill, adjacency subset DP
gcc -O3 -march=native -fopenmp -fno-math-errno -DNARROW -DPENT -DCLQ3 -o lensc_opt3 lensc_opt3.c
gcc -O3 -march=native -fopenmp -fno-math-errno -DNARROW -DPENT -DCLQ3 -DCHECK_REUSE -o lensc_check3 lensc_opt3.c
gcc -O3 -march=native -fopenmp -DNARROW -DPENT -DCLQ3 -o lensc_ref lensc_ref.c
echo BUILD_OK
