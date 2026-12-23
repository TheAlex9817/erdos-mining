#!/bin/sh
# Regenerate hashes.txt: SHA-256 of every file in this directory except
# hashes.txt itself, sorted by path.  Run from anywhere.
set -eu
cd "$(dirname "$0")/.."
find . -type f ! -name hashes.txt -print0 | sort -z | xargs -0 sha256sum > hashes.txt
wc -l hashes.txt
