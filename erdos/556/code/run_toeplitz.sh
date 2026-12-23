#!/usr/bin/env bash
# Toeplitz (translation-invariant) 3-colourings: exhaustive checks.
#
# T(n) := largest N in the scanned range for which SOME Toeplitz colouring
#         of K_N avoids a monochromatic C_n.  A Toeplitz colouring is a
#         genuine colouring, so T(n) <= R_3(C_n) - 1; the converse can fail.
#
# For every n we scan a whole interval of N (not just one value), because
# the property is not monotone in N.  All scans are exhaustive over the
# 3^floor(N/2) Toeplitz colourings; the C program reports "undecided" (and
# a nonzero exit code) if any difference set exceeds its node budget.
set -u
cd "$(dirname "$0")/.."
BIN=bin/toeplitz
LOG=logs/toeplitz
mkdir -p "$LOG"
: > "$LOG/table.log"

scan() { # n Nmin Nmax
  local n=$1 lo=$2 hi=$3 N best=0
  for N in $(seq "$lo" "$hi"); do
    out=$("$BIN" "$N" "$n" exhaust) || { echo "UNDECIDED n=$n N=$N"; return 1; }
    good=$(echo "$out" | sed -n 's/.*good=\([0-9]*\).*/\1/p')
    echo "n=$n N=$N $out" >> "$LOG/table.log"
    [ "$good" -gt 0 ] && best=$N
  done
  echo "T($n) >= $best (largest good N in [$lo,$hi]; scanned exhaustively)" \
    | tee -a "$LOG/table.log"
}

scan 3 3 18
scan 4 4 13
scan 5 5 19
scan 6 6 15
scan 7 7 27
scan 8 8 18
scan 9 9 36
scan 10 10 22
