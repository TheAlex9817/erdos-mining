#!/bin/sh
# Full reproduction of the exact census and verification.
# Usage: sh code/run_all.sh N OUTDIR [B] [THREADS]
set -eu
DIR=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
N=${1:-100000}
OUT=${2:-/tmp/opencode/770/repro}
B=${3:-5000}
T=${4:-2}
SCRATCH=/tmp/opencode/770
mkdir -p "$SCRATCH" "$OUT"
curl -sS -o "$SCRATCH/b263647.txt" https://oeis.org/A263647/b263647.txt
python3 "$DIR/code/minimal_bad.py" "$B" "$SCRATCH/minimal_B${B}.txt"
sh "$DIR/code/build.sh"
nice -n 10 "$DIR/code/census" "$N" "$B" "$SCRATCH/minimal_B${B}.txt" "$OUT" "$T"
python3 "$DIR/code/witness_certs.py" "$OUT/minimal_bad_divisors.txt" "$OUT/witness_certs.tsv"
python3 "$DIR/code/verify.py" "$OUT" "$SCRATCH/b263647.txt"
python3 "$DIR/code/independent_full.py" "$N" "$SCRATCH/minimal_B${B}.txt" "$OUT/status.bin"
python3 "$DIR/code/stats.py" "$OUT"
echo "all checks passed; results in $OUT"
