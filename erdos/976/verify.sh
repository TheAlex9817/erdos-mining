#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
echo "Verifying manifest..."
sha256sum -c manifest.sha256 >/dev/null && echo "manifest OK"
echo "Verifying records primality/divisibility (sample)..."
cd results && python3 ../code/verify.py 10000 && cd ..
echo "All checks passed."
