#!/bin/sh
# Assemble the evidence bundle for erdos/19 from a run directory.
# usage: sh collect_evidence.sh /tmp/opencode/erdos19 /home/alexis/Documentos/git/General/erdos/19
set -u
SRC=${1:-/tmp/opencode/erdos19}
DST=${2:-/home/alexis/Documentos/git/General/erdos/19}
mkdir -p "$DST/code" "$DST/logs"

cp "$SRC"/efl_census.cpp "$SRC"/ref.py "$SRC"/verify_sample.py "$SRC"/verify_z3.py \
   "$SRC"/decide_hard.py "$SRC"/aggregate.py "$SRC"/run_sweep13.sh "$DST/code/" 2>/dev/null

for f in q8.log q9.log q10.log hard11.log hard11b.log hard11_z3.log \
         verify_small.log z3_d10.log run11.log run12.log run12f.log pipeline.log; do
    [ -f "$SRC/$f" ] && cp "$SRC/$f" "$DST/logs/"
done
# per-chunk sweep tallies and hard-instance decisions
for f in "$SRC"/sweep13_*.txt; do
    [ -f "$f" ] && cp "$f" "$DST/logs/"
done
for f in "$SRC"/sweep13_*.txt.hard; do
    [ -f "$f" ] && cp "$f" "$DST/logs/"
done
for f in "$SRC"/sweep13_*.txt.hard.decided; do
    [ -f "$f" ] && cp "$f" "$DST/logs/"
done

cat > "$DST/hashes.txt" <<EOF
# SHA-256 of the evidence files, $(date -u +%Y-%m-%dT%H:%M:%SZ)
# code
$(cd "$DST" && sha256sum code/* 2>/dev/null)
# logs
$(cd "$DST" && sha256sum logs/* 2>/dev/null)
EOF
cat "$DST/hashes.txt"
