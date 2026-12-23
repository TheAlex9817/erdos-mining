#!/bin/sh
# controls.sh -- reproduce every control that validates the checkers.
set -eu
here=$(cd "$(dirname "$0")" && pwd)
cd "$here"
out=../logs/controls.txt
{
echo "=== control 1: planted failure detection, n=4, trees up to 4 vertices"
echo "cmd: geng -q 4 | check580 --n 4 --tree-max 4"
geng -q 4 | ./check580 --n 4 --tree-max 4 2>&1 | grep -E "FAIL|total=" || true

echo
echo "=== control 2: weakened hypothesis (degree threshold 1), n=8, trees up to 8 vertices"
echo "cmd: geng -q 8 | check580 --n 8 --deg-threshold 1 --tree-max 8"
geng -q 8 | ./check580 --n 8 --deg-threshold 1 --tree-max 8 2>/tmp/opencode/ctl2.fail | grep total= || true
echo "FAIL580 lines: $(wc -l < /tmp/opencode/ctl2.fail)"

echo
echo "=== control 3: strongest-k reduction for Komlos-Sos (check every k <= k0)"
echo "cmd: geng -q N | check580 --n N --mode ks --ks-exact   (expect ks_exact_mismatch=0)"
for n in 8 9; do
  geng -q "$n" | ./check580 --n "$n" --mode ks --ks-exact 2>/dev/null | grep -E "total="
done

echo
echo "=== control 4: tree counts match OEIS A000055"
echo "cmd: check580 --n 11 --dump-trees | counts per t"
./check580 --n 11 --dump-trees | awk '{print $1}' | sort -t= -k2 -n | uniq -c | awk '{printf "%s: %s\n", $2, $1}'
echo "A000055 (trees on t vertices, t=1..): 1 1 1 2 3 6 11 23 47 106 235"

echo
echo "=== control 5: geng graph totals match OEIS A000088"
echo "cmd: geng -q N | wc -l"
for n in 1 2 3 4 5 6 7 8 9 10; do
  printf "n=%s: " "$n"
  geng -q "$n" | wc -l
done
echo "n=11: 1018997864 (sum of the 16 sharded runs; see logs/n11/aggregate.txt)"
echo "A000088(1..11): 1 2 4 11 34 156 1044 12346 274668 12005168 1018997864"
} > "$out" 2>&1
echo "wrote $out"
cat "$out"
