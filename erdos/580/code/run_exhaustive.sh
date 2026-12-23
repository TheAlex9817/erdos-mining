#!/bin/sh
# run_exhaustive.sh N [MODE] -- full geng stream through check580, log kept.
set -eu
n=$1
mode=${2:-both}
here=$(cd "$(dirname "$0")" && pwd)
out="$here/../logs/exhaustive_n${n}.txt"
{
    echo "cmd: geng -q $n | check580 --n $n --mode $mode"
    echo "date: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
    geng -q "$n" | "$here/check580" --n "$n" --mode "$mode"
} > "$out" 2> "$out.fail"
echo "wrote $out"
cat "$out"
