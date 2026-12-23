#!/bin/sh
# Re-download the external data snapshots committed under data/ (network needed).
# Snapshots were taken on 2026-12-23 (UTC) and are committed for reproducibility.
set -eu
cd "$(dirname "$0")/.."
curl -fsSL https://oeis.org/A000001/b000001.txt -o data/oeis_A000001_b000001.txt
curl -fsSL https://oeis.org/A000679/b000679.txt -o data/oeis_A000679_b000679.txt
echo "downloaded:"
sha256sum data/oeis_A000001_b000001.txt data/oeis_A000679_b000679.txt
