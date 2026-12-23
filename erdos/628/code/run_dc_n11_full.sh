#!/bin/bash
# Unpruned double-critical census over ALL 11-vertex graphs, split into 16
# geng residue classes.  No min-degree pruning is used, so this run depends
# on no structural theorem about double-critical graphs.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
root=$(dirname "$here")
N=11
MOD=16
mkdir -p "$root/tmp"
for r in $(seq 0 $((MOD - 1))); do
    (
        geng -q $N $r/$MOD \
            | "$here/elt628" --mode dc > "$root/tmp/dc_n${N}_r${r}.txt"
    ) &
done
wait
cat "$root"/tmp/dc_n${N}_r*.txt > "$root/certificates/dc_n11_full.txt"
rm -f "$root"/tmp/dc_n${N}_r*.txt
echo DC_N11_FULL_DONE
