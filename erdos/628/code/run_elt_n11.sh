#!/bin/bash
# Exhaustive Erdos-Lovasz Tihany scan over ALL 11-vertex graphs.
# geng 11 splits the 1,018,997,864 graphs into 16 residue classes; each
# class is scanned by elt628 in ELT mode, its full certificate stream is
# hashed, and every 10000th certificate line is kept as a sample.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
root=$(dirname "$here")
N=11
MOD=16
mkdir -p "$root/tmp"
for r in $(seq 0 $((MOD - 1))); do
    (
        geng -q $N $r/$MOD \
            | "$here/elt628" --mode elt --summary "$root/logs/elt_n${N}_r${r}.summary" \
            > "$root/tmp/elt_n${N}_r${r}.cert"
    ) &
done
wait
for r in $(seq 0 $((MOD - 1))); do
    sha256sum "$root/tmp/elt_n${N}_r${r}.cert" | awk '{print $1}' \
        > "$root/logs/elt_n${N}_r${r}.sha256"
    awk 'NR % 10000 == 0' "$root/tmp/elt_n${N}_r${r}.cert" \
        > "$root/certificates/elt_n${N}_r${r}_sample.cert"
done
cat "$root"/logs/elt_n${N}_r*.summary > "$root/logs/elt_n${N}.summary.parts"
echo "N11_ELT_DONE"
