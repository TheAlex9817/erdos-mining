#!/bin/sh
# Chunked, resumable 13-point colouring sweep.
# Each chunk re-loads the 12-point level and writes its own tally file, so a
# run killed part-way keeps every completed chunk.
# usage: NCHUNKS=16 sh run_sweep13.sh [threads]
set -u
N=${NCHUNKS:-16}
T=${1:-16}
for i in $(seq 0 $((N - 1))); do
    if [ -s "sweep13_$i.txt" ]; then
        echo "chunk $i already done"
        continue
    fi
    echo "chunk $i / $N"
    ./efl_census --load-level lvl12.bin --start-v 12 --sweep 13 --threads "$T" \
        --chunks "$N" --chunk-index "$i" --out "sweep13_$i.txt" > "sweep13_$i.log" 2>&1
    tail -1 "sweep13_$i.log"
done
echo ALL_DONE
