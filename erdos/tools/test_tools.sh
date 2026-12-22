#!/usr/bin/env bash
# Reproducible functional test of the vendored SAT/UNSAT certificate toolchain.
#
# Usage: ./test_tools.sh          (works from any directory)
#
# For each UNSAT CNF it runs the full chain
#   CaDiCaL --no-binary (DRAT proof) -> drat-trim (verify) -> drat-trim -L (LRAT)
#   -> cake_lpr (verify LRAT)
# and for a SAT CNF it checks CaDiCaL's SAT exit code. Logs go to logs/.
set -u

TOOLS_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BIN="$TOOLS_DIR/bin"
TESTS="$TOOLS_DIR/tests"
LOGS="$TOOLS_DIR/logs"
WORK="$TOOLS_DIR/work/test"
CADICAL="$BIN/cadical"
DRAT_TRIM="$BIN/drat-trim"
CAKE_LPR="$BIN/cake_lpr"

mkdir -p "$LOGS" "$WORK"

pass=0
fail=0
ok()  { echo "PASS: $*"; pass=$((pass + 1)); }
bad() { echo "FAIL: $*"; fail=$((fail + 1)); }

# ---------------------------------------------------------------- binaries
for t in cadical drat-trim cake_lpr; do
  if [ -x "$BIN/$t" ]; then ok "binary present: bin/$t"; else bad "binary missing: bin/$t"; fi
done

{
  echo "date: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo "cadical: $("$CADICAL" --version 2>&1)"
  echo "cake_lpr: $("$CAKE_LPR" 2>&1 | head -3)"
} > "$LOGS/versions.log" 2>&1

# ------------------------------------------------------------ test inputs
python3 "$TESTS/gen_cnf.py" php 5 4 > "$TESTS/php_5_4.cnf" 2>> "$LOGS/gen_cnf.log" \
  || bad "could not generate php_5_4.cnf"
python3 "$TESTS/gen_cnf.py" k4col 4 3 > "$TESTS/k4_3col.cnf" 2>> "$LOGS/gen_cnf.log" \
  || bad "could not generate k4_3col.cnf"

# ------------------------------------------------------------- test cases
run_case() {  # $1 = cnf, $2 = expected SAT|UNSAT
  local cnf="$1" expect="$2" base drat lrat rc
  base="$(basename "$cnf" .cnf)"
  drat="$WORK/$base.drat"
  lrat="$WORK/$base.lrat"

  "$CADICAL" --no-binary "$cnf" "$drat" > "$LOGS/$base.cadical.log" 2>&1
  rc=$?

  if [ "$expect" = SAT ]; then
    if [ "$rc" -eq 10 ]; then ok "cadical returns SAT (10) on $base"; else bad "cadical exit $rc on $base (expected 10)"; fi
    return
  fi

  if [ "$rc" -eq 20 ]; then ok "cadical returns UNSAT (20) on $base"; else bad "cadical exit $rc on $base (expected 20)"; return; fi

  "$DRAT_TRIM" "$cnf" "$drat" > "$LOGS/$base.drat-trim.log" 2>&1
  if grep -q 's VERIFIED' "$LOGS/$base.drat-trim.log"; then ok "drat-trim verified $base.drat"; else bad "drat-trim rejected $base.drat"; fi

  "$DRAT_TRIM" "$cnf" "$drat" -L "$lrat" > "$LOGS/$base.drat2lrat.log" 2>&1
  if [ -s "$lrat" ]; then ok "drat-trim -L elaborated $base.lrat"; else bad "drat-trim -L produced no LRAT for $base"; fi

  "$CAKE_LPR" "$cnf" "$lrat" > "$LOGS/$base.cake_lpr.log" 2>&1
  if grep -q 's VERIFIED UNSAT' "$LOGS/$base.cake_lpr.log"; then ok "cake_lpr verified $base.lrat"; else bad "cake_lpr rejected $base.lrat"; fi
}

run_case "$TESTS/unsat_small.cnf" UNSAT
run_case "$TESTS/sat_small.cnf" SAT
run_case "$TESTS/php_5_4.cnf" UNSAT
run_case "$TESTS/k4_3col.cnf" UNSAT

# ------------------------------------------- negative control: bad proof
# A truncated proof must NOT verify. (The small formula is rejected only
# because it is UNSAT by plain propagation, so use the pigeonhole instance.)
head -n 5 "$WORK/php_5_4.drat" > "$WORK/php_5_4_bad.drat"
"$DRAT_TRIM" "$TESTS/php_5_4.cnf" "$WORK/php_5_4_bad.drat" > "$LOGS/php_5_4_bad.drat-trim.log" 2>&1
if grep -q 's VERIFIED' "$LOGS/php_5_4_bad.drat-trim.log"; then
  bad "drat-trim accepted a truncated php_5_4 proof"
else
  ok "drat-trim rejects a truncated php_5_4 proof (negative control)"
fi

echo
echo "summary: $pass passed, $fail failed"
[ "$fail" -eq 0 ]
