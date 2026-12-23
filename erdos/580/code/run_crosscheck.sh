#!/bin/sh
# run_crosscheck.sh N MOD
# Generates one graph6 stream (geng -q N 0/MOD), runs the C++ checker and the
# independent Python verifier on the same bytes and diffs their per-graph
# verdict lines.  MOD=1 means the full stream.
set -eu
n=$1
mod=${2:-1}
here=$(cd "$(dirname "$0")" && pwd)
out="$here/../logs/crosscheck"
mkdir -p "$out"
tag=n${n}_mod${mod}
g6=/tmp/opencode/g_${tag}.g6
if [ "$mod" -eq 1 ]; then
    geng -q "$n" > "$g6"
else
    geng -q "$n" 0/"$mod" > "$g6"
fi
"$here/check580" --n "$n" --verdicts < "$g6" > "$out/$tag.cpp.txt" 2> "$out/$tag.cpp.fail"
python3 "$here/verify580.py" < "$g6" > "$out/$tag.py.txt"
lines=$(wc -l < "$g6")
if diff -q "$out/$tag.cpp.txt" "$out/$tag.py.txt" > /dev/null; then
    echo "$tag: AGREE on $lines graphs ($(sha256sum "$g6" | cut -d' ' -f1) stream)"
else
    echo "$tag: DISAGREE on $lines graphs"
    diff "$out/$tag.cpp.txt" "$out/$tag.py.txt" | head -20
    exit 1
fi
