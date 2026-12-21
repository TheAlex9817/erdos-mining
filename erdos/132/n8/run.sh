#!/bin/sh
# Reproduce the certificate for Erdos #132, n=8, profile {1,9,9,9}.
# Requires only Python 3 (no third-party packages).
set -e
cd "$(dirname "$0")"
python3 selftest.py
python3 n8search.py 0 870 400000 40 | tee certificate.log
