#!/bin/sh
# Regenerate hashes.txt: SHA-256 of every tracked-source file in this
# directory except hashes.txt itself, sorted by path.  Compiled binaries
# (bin/) and Python caches are not part of the record.  Run from anywhere.
set -eu
cd "$(dirname "$0")/.."
find . -type f ! -name hashes.txt \
    ! -path './bin/*' ! -path '*/__pycache__/*' -print0 \
    | sort -z | xargs -0 sha256sum > hashes.txt
wc -l hashes.txt
