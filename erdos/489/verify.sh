#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
# Recompute small cases and compare to stored results
for X in 10 100 1000; do
  ./code/sieve "$X" "$TMP/check_${X}.txt" >/dev/null
  if ! diff -q "results/run_${X}.txt" "$TMP/check_${X}.txt" >/dev/null; then
    echo "MISMATCH for X=$X"; exit 1;
  fi
done
echo "small-case reproducibility: OK"
# Manifest check
sha256sum -c manifest.sha256
