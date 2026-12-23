#!/bin/bash
# Record sha256 of every source in the closure plus the comparator challenge.
set -eu
BASE=/home/alexis/erdos968-verify
SRC=$BASE/openai-math-adc/lean
OUT=$BASE/openai-968-sha256.txt
: > "$OUT"
while read -r M; do
  P=${M//.//}
  sha256sum "$SRC/$P.lean"
done < "$BASE/module-order.txt" >> "$OUT"
sha256sum "$SRC/ComparatorChallenges/PrimeGaps.lean" >> "$OUT"
echo "entries: $(wc -l < "$OUT")"
echo "manifest sha256: $(sha256sum "$OUT" | cut -d' ' -f1)"
