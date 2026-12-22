#!/usr/bin/env bash
# sat.sh - wrapper around the vendored SAT/UNSAT certificate toolchain.
#
# All tools live in erdos/tools/bin and are built from sources in
# erdos/tools/vendor (see README.md). Nothing outside this directory is used.
#
# Usage:
#   sat.sh solve   <cnf> [proof.drat]        run CaDiCaL (exit 10=SAT, 20=UNSAT)
#   sat.sh drat    <cnf> <proof.drat>        verify a DRAT proof with drat-trim
#   sat.sh lrat    <cnf> <proof.drat> <out.lrat>
#                                           elaborate DRAT into LRAT (drat-trim -L)
#   sat.sh lpr     <cnf> <proof.lrat>        verify LRAT/LPR with cake_lpr
#   sat.sh lsr     <cnf> <proof.lsr>         verify binary LSR with cake_lsr
#   sat.sh certify <cnf> [workdir]           full UNSAT pipeline:
#                                           CaDiCaL -> DRAT -> drat-trim -> LRAT -> cake_lpr
#
# Exit codes: 0 = ok/verified, 10 = SAT, 20 = UNSAT (uncertified), 1 = error.
set -u

TOOLS_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BIN="$TOOLS_DIR/bin"
CADICAL="${CADICAL:-$BIN/cadical}"
DRAT_TRIM="${DRAT_TRIM:-$BIN/drat-trim}"
CAKE_LPR="${CAKE_LPR:-$BIN/cake_lpr}"
CAKE_LSR="${CAKE_LSR:-$BIN/cake_lsr}"

die() { echo "sat.sh: $*" >&2; exit 1; }
need() { [ -x "$1" ] || die "missing executable: $1 (see README.md)"; }

cmd="${1:-}"
case "$cmd" in
  solve)
    [ $# -ge 2 ] || die "usage: sat.sh solve <cnf> [proof.drat]"
    need "$CADICAL"
    if [ $# -ge 3 ]; then
      "$CADICAL" --no-binary "$2" "$3"
    else
      "$CADICAL" "$2"
    fi
    ;;
  drat)
    [ $# -eq 3 ] || die "usage: sat.sh drat <cnf> <proof.drat>"
    need "$DRAT_TRIM"
    "$DRAT_TRIM" "$2" "$3"
    ;;
  lrat)
    [ $# -eq 4 ] || die "usage: sat.sh lrat <cnf> <proof.drat> <out.lrat>"
    need "$DRAT_TRIM"
    "$DRAT_TRIM" "$2" "$3" -L "$4"
    ;;
  lpr)
    [ $# -eq 3 ] || die "usage: sat.sh lpr <cnf> <proof.lrat>"
    need "$CAKE_LPR"
    "$CAKE_LPR" "$2" "$3"
    ;;
  lsr)
    [ $# -eq 3 ] || die "usage: sat.sh lsr <cnf> <proof.lsr>"
    need "$CAKE_LSR"
    "$CAKE_LSR" "$2" "$3"
    ;;
  certify)
    [ $# -ge 2 ] || die "usage: sat.sh certify <cnf> [workdir]"
    need "$CADICAL"; need "$DRAT_TRIM"; need "$CAKE_LPR"
    cnf="$2"
    work="${3:-$TOOLS_DIR/work/certify}"
    mkdir -p "$work"
    base="$(basename "$cnf" .cnf)"
    drat="$work/$base.drat"
    lrat="$work/$base.lrat"
    log="$work/$base.cadical.log"
    "$CADICAL" --no-binary "$cnf" "$drat" > "$log" 2>&1
    rc=$?
    if [ "$rc" -eq 10 ]; then
      echo "SAT: $cnf (solver exit 10, no UNSAT certificate needed)"
      exit 0
    fi
    [ "$rc" -eq 20 ] || die "CaDiCaL failed with exit $rc (see $log)"
    "$DRAT_TRIM" "$cnf" "$drat" > "$work/$base.drat-trim.log" 2>&1 || die "drat-trim rejected $drat"
    grep -q 's VERIFIED' "$work/$base.drat-trim.log" || die "drat-trim did not print s VERIFIED"
    "$DRAT_TRIM" "$cnf" "$drat" -L "$lrat" > "$work/$base.drat2lrat.log" 2>&1 || die "drat-trim -L failed"
    "$CAKE_LPR" "$cnf" "$lrat" > "$work/$base.cake_lpr.log" 2>&1 || die "cake_lpr rejected $lrat"
    grep -q 's VERIFIED UNSAT' "$work/$base.cake_lpr.log" || die "cake_lpr did not print s VERIFIED UNSAT"
    echo "UNSAT certified: $cnf"
    echo "  DRAT: $drat"
    echo "  LRAT: $lrat"
    ;;
  *)
    sed -n '2,25p' "$0"
    exit 1
    ;;
esac
