#!/bin/sh
# Exhaustive verification of the small cases with nauty geng + the C checker.
# Each geng class is a superset of the graphs we must inspect:
#   k=3: triangle-free  (-t) because no C3 means triangle-free
#   k=4: C4-free        (-f) because no C4
#   k=5: C5-free        (-p) because no C5
# geng enumerates every graph of the class up to isomorphism; both the
# no-C_k and the alpha<n conditions are isomorphism invariant.
set -u
ROOT=$(cd "$(dirname "$0")/.." && pwd)
BIN="$ROOT/code/exhaustive_geng"
GENG=${GENG:-geng}
mkdir -p "$ROOT/logs"
[ -x "$BIN" ] || gcc -O2 -o "$BIN" "$ROOT/code/exhaustive_geng.c"

run() {
  N=$1; k=$2; n=$3; flag=$4
  LOG="$ROOT/logs/geng_exhaustive_N${N}_k${k}_n${n}.log"
  {
    echo "# date: $(date -u '+%Y-%m-%dT%H:%M:%SZ')"
    echo "# nauty: $($GENG --version)"
    echo "# command: $GENG $flag $N | ./code/exhaustive_geng $N $k $n 20"
    echo "# meaning: R(C_$k,K_$n) > $N iff a graph is found; expect 0 for N = (k-1)(n-1)+1"
    $GENG $flag $N | "$BIN" $N $k $n 20
    echo "# exit: $?"
  } > "$LOG" 2>&1
  echo "wrote $LOG"
  grep -E 'SUMMARY|WITNESS' "$LOG" | tail -3
}

# exact upper bounds (expect zero graphs without C_k and alpha < n)
run 6  3 3 -t
run 7  4 3 -f
run 9  5 3 -p
run 10 4 4 -f
# matching lower bounds one vertex below (expect witnesses)
run 5  3 3 -t
run 6  4 3 -f
run 8  5 3 -p
run 9  4 4 -f
