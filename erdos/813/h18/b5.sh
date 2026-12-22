#!/bin/sh
# B5 = max n such that a K5-free graph on n vertices has every 6-set triangular
for n in 11 12 13 14 15 16 17 18; do
  found=0; inconclusive=0
  for d in $(seq 0 $((n-1))); do
    full=$(timeout 300 ./search813_k $n 6 5 $d 1 1 0 1)
    sol=$(printf '%s\n' "$full" | grep -m1 '^SOL')
    don=$(printf '%s\n' "$full" | grep -m1 '^DONE')
    if [ -n "$sol" ]; then found=1; echo "n=$n SAT at Delta=$d"; break; fi
    if [ -z "$don" ]; then inconclusive=1; echo "n=$n d=$d TIMEOUT"; fi
  done
  if [ $found -eq 1 ]; then continue; fi
  if [ $inconclusive -eq 0 ]; then echo "n=$n UNSAT for all Delta => B5 = $((n-1))"; break; fi
  echo "n=$n INCONCLUSIVE"; break
done
