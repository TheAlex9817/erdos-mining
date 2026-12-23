#!/usr/bin/env bash
# Controls for the Erdos #982 lattice search.
#  - positive controls: known M values (square, rhombus, rectangle, hexagon)
#  - rejection controls: non-convex point sets must be refused
#  - cyclic control: the solved concyclic variant, R(v) >= floor(n/2) at every vertex
#  - direction-aware calibration: tampered certificates must be REFUSED
#  - determinism: identical runs byte for byte
# Every line of this output is kept in logs/controls.txt.
set -uo pipefail
cd "$(dirname "$0")/.."
SCRATCH=$(mktemp -d /tmp/opencode/erdos982.XXXXXX)
trap 'rm -rf "$SCRATCH"' EXIT
fail=0
{
  echo "== verify982.py controls =="
  python3 code/verify982.py controls || fail=1

  echo "== determinism control =="
  # certificates embed wall_seconds, so compare the deterministic content only
  ./code/enum_convex --L 4 --n 6 2>/dev/null | grep -v '^wall_seconds' > "$SCRATCH/det1.txt"
  ./code/enum_convex --L 4 --n 6 2>/dev/null | grep -v '^wall_seconds' > "$SCRATCH/det2.txt"
  if cmp -s "$SCRATCH/det1.txt" "$SCRATCH/det2.txt"; then
    echo "OK two identical runs agree byte for byte (excluding the wall_seconds line)"
  else
    echo "FAIL nondeterministic output"; fail=1
  fi

  echo "== tampered-M control (must be rejected) =="
  f=certificates/enum_L4_n8.txt
  # keep the header and every line, but change the M of the first stored MIN line
  awk 'BEGIN{done=0} { if (!done && $1=="MIN") { sub(/M=[0-9]+/,"M=99"); done=1 } print }' "$f" > "$SCRATCH/tamperM.txt"
  if python3 code/verify982.py file "$SCRATCH/tamperM.txt" > "$SCRATCH/tamperM.out" 2>&1; then
    echo "FAIL tampered M was accepted"; cat "$SCRATCH/tamperM.out"; fail=1
  else
    echo "OK tampered M rejected:"; sed 's/^/    /' "$SCRATCH/tamperM.out"
  fi

  echo "== tampered-count control (must be rejected by exhaustive crosscheck) =="
  sed 's/^count_convex .*/count_convex 999/' certificates/enum_L3_n5.txt > "$SCRATCH/tamperC.txt"
  if python3 code/verify982.py exhaustive "$SCRATCH/tamperC.txt" > "$SCRATCH/tamperC.out" 2>&1; then
    echo "FAIL tampered count was accepted"; cat "$SCRATCH/tamperC.out"; fail=1
  else
    echo "OK tampered count rejected:"; sed 's/^/    /' "$SCRATCH/tamperC.out"
  fi

  echo "== non-convex-set control (must be rejected) =="
  # square (0,0),(2,0),(2,2),(0,2) plus its centre (1,1) in the L=2 grid:
  # grid indices 0 2 8 6 4; the set is not in convex position.
  printf '# enum_convex L=2 n=5 grid=9 points\ncount_convex 0\nmin_M 3\nnum_minimizers 1\nequality_cases_M_le_floor_half 0\nhist M=3:1\nwall_seconds 0.000\n# stored minimizers (canonical cyclic order, grid indices)\nMIN M=3 0 2 8 6 4\n' > "$SCRATCH/nonconvex.txt"
  if python3 code/verify982.py file "$SCRATCH/nonconvex.txt" > "$SCRATCH/nonconvex.out" 2>&1; then
    echo "FAIL non-convex stored polygon was accepted"; fail=1
  else
    echo "OK non-convex stored polygon rejected:"; sed 's/^/    /' "$SCRATCH/nonconvex.out"
  fi

  echo "CONTROLS $([ $fail -eq 0 ] && echo OK || echo FAILED)"
  [ $fail -eq 0 ]
} > logs/controls.txt 2>&1
rc=$?
cat logs/controls.txt
exit $rc
