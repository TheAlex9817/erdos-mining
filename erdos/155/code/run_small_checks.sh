#!/usr/bin/env bash
# Re-run small exhaustive threshold checks with solve_pair.
# Usage: bash code/run_small_checks.sh [path-to-solve_pair-binary]
set -euo pipefail
BIN="${1:-/tmp/opencode/155/solve_pair}"
echo "Solver binary: $BIN"
echo
echo "UNSAT checks just below L2_pair(Delta)=1+A010895(Delta-1):"
while read -r D M note; do
  echo "--- D=$D M=$M ($note) ---"
  nice -n 10 "$BIN" "$D" "$M"
done <<'PAIRS'
2 1 Delta=2 below Lpair=3
3 6 Delta=3 below Lpair=8
4 12 Delta=4 below Lpair=14
5 21 Delta=5 below Lpair=23
6 33 Delta=6 below Lpair=35
7 50 Delta=7 below Lpair=52
PAIRS
echo
echo "SAT check at the Delta=5 threshold M=22 (expects L2_pair=23):"
echo "--- D=5 M=22 ---"
nice -n 10 "$BIN" 5 22
