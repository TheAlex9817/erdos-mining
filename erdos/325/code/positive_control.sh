#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
g++ -O2 -o "$TMP/enum_pc" code/enumerate.cpp
"$TMP/enum_pc" 3 85401 "$TMP/pc_sorted.txt" 2>/dev/null
awk '{print $2}' results/b004825.txt | head -10000 > "$TMP/pc_bvals.txt"
head -10000 "$TMP/pc_sorted.txt" > "$TMP/pc_svals.txt"
diff -q "$TMP/pc_bvals.txt" "$TMP/pc_svals.txt" && echo "POSITIVE CONTROL PASS: 10000 terms match"
