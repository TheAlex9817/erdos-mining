#!/usr/bin/env bash
# Regenerate hashes.txt: SHA-256 of every file in erdos/167 except hashes.txt
# itself and build products.  Run from anywhere.
set -euo pipefail
cd "$(dirname "$0")/.."
find . -type f ! -name hashes.txt ! -path './.git/*' ! -path '*/__pycache__/*' ! -name '*.pyc' ! -name '*.o' ! -name 'tuza_sweep' \
    ! -path './out/*' -print0 | sort -z | xargs -0 sha256sum > hashes.txt
echo "wrote hashes.txt with $(wc -l < hashes.txt) entries"
