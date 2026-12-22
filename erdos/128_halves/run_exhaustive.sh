#!/usr/bin/env bash
# Reproduce the exhaustive checks for Erdős #128 reported in this directory.
#
# Requirements: nauty (geng) and a C compiler.  Set GENG to the geng binary,
# e.g.  GENG=/path/to/nauty2_9_3/geng ./run_exhaustive.sh
#
# For n = 13, 14 only graphs with enough edges are generated: if every
# floor(n/2)-subset spans at least r = floor(n^2/50)+1 edges then, averaging
# over all subsets, e(G) * C(n-2, m-2) >= r * C(n, m).  This gives e >= 21
# for n = 13 and e >= 18 for n = 14.  Graphs below the bound cannot be
# counterexamples, so skipping them loses nothing.
set -euo pipefail
GENG=${GENG:-geng}
CC=${CC:-gcc}
cd "$(dirname "$0")"

$CC -O2 -o check128 check128.c

for n in 8 9 10 11 12; do
  printf 'n=%s: ' "$n"
  "$GENG" -t -q "$n" | ./check128
done

printf 'n=13: '
"$GENG" -t -q 13 21:42 | ./check128

for i in $(seq 0 15); do
  "$GENG" -t -q 14 18:49 "$i"/16 | ./check128 &
done
wait
