#!/usr/bin/env bash
# Reproduce every computational artifact in erdos/982.
# Budget: <= 20 min wall, <= 4 threads (single-threaded here), <= 2 GB RAM.
# Usage: bash code/run_all.sh
set -uo pipefail
cd "$(dirname "$0")/.."
mkdir -p certificates logs

echo "== started $(date -u +%Y-%m-%dT%H:%M:%SZ) =="
SECONDS=0

# 1. build
if ! g++ -O2 -march=native -o code/enum_convex code/enum_convex.cpp 2> logs/build_enum.txt; then
  echo "BUILD FAILED"; cat logs/build_enum.txt; exit 1
fi
echo "build OK" | tee logs/build_enum.txt

# 2. exhaustive runs (per-run wall and max RSS recorded in logs/time_*.txt)
run() {
  local L=$1 n=$2
  /usr/bin/time -v -o "logs/time_L${L}_n${n}.txt" \
    ./code/enum_convex --L "$L" --n "$n" > "certificates/enum_L${L}_n${n}.txt" 2>/dev/null
  printf "L=%d n=%d %s\n" "$L" "$n" \
    "$(awk '/count_convex|min_M|num_minimizers|equality|wall_seconds/{printf "%s ",$0}' "certificates/enum_L${L}_n${n}.txt")"
}
for n in 4 5 6 7 8; do run 3 "$n"; done
for n in 3 4 5 6 7 8 9; do run 4 "$n"; done
for n in 3 4 5 6 7 8 9; do run 5 "$n"; done
for n in 3 4 5 6 7 8 9; do run 6 "$n"; done
for n in 6 7 8 9; do run 7 "$n"; done
for n in 6 7 8; do run 8 "$n"; done
run 9 6

# 3. independent verification of every stored certificate line
: > logs/verify_all.txt
for f in certificates/enum_*.txt; do
  python3 code/verify982.py file "$f" >> logs/verify_all.txt 2>&1 || { echo "VERIFY FAILED $f"; exit 1; }
done
echo "verified $(grep -c '^OK file' logs/verify_all.txt) certificate files"

# 4. independent full re-enumeration (Python, itertools) for selected boxes
: > logs/crosscheck.txt
while read -r L n; do
  python3 code/verify982.py exhaustive "certificates/enum_L${L}_n${n}.txt" >> logs/crosscheck.txt 2>&1 \
    || { echo "CROSSCHECK FAILED L=$L n=$n"; exit 1; }
done <<'EOF'
3 5
3 6
3 7
4 5
4 6
4 7
5 6
EOF
cat logs/crosscheck.txt

# 5. controls (also checks that a tampered certificate is rejected)
bash code/controls.sh

echo "== total wall: ${SECONDS}s =="
echo "== finished $(date -u +%Y-%m-%dT%H:%M:%SZ) =="
