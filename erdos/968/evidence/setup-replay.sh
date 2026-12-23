#!/bin/bash
# Build the Erdős #968 replay project: copy the exact OAI closure sources from
# the adc7f124 export and link against the prebuilt Mathlib in this machine.
set -eu
BASE=/home/alexis/erdos968-verify
SRC=$BASE/openai-math-adc/lean
DST=$BASE/replay
REF=/home/alexis/erdos138-verify/replay

rm -rf "$DST"
mkdir -p "$DST"

# Project config: same toolchain and Mathlib pin as openai/math at adc7f124.
cp "$REF/lake-manifest.json" "$DST/"
cp "$REF/lean-toolchain" "$DST/"
cat > "$DST/lakefile.lean" <<'EOF'
import Lake
open Lake DSL

package replay968 where
  leanOptions := #[⟨`autoImplicit, false⟩]

require mathlib from git
  "https://github.com/leanprover-community/mathlib4" @ "d13f23b723b8a846827a245b89c10fc7d3f11612"

lean_lib OAI
lean_lib ComparatorChallenges
lean_lib Verify
EOF

# Reuse the prebuilt dependency packages (Mathlib d13f23b7) via symlinks.
mkdir -p "$DST/.lake/packages"
for d in "$REF"/.lake/packages/*; do
  ln -s "$d" "$DST/.lake/packages/$(basename "$d")"
done

# Copy exactly the modules in the computed closure, preserving layout.
while read -r M; do
  P=${M//.//}
  mkdir -p "$DST/$(dirname "$P")"
  cp "$SRC/$P.lean" "$DST/$P.lean"
done < "$BASE/module-order.txt"

# Comparator challenge for the statement match.
mkdir -p "$DST/ComparatorChallenges"
cp "$SRC/ComparatorChallenges/PrimeGaps.lean" "$DST/ComparatorChallenges/PrimeGaps.lean"

echo "modules copied: $(while read -r M; do echo "$M"; done < "$BASE/module-order.txt" | wc -l)"
echo "setup complete: $DST"
