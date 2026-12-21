#!/bin/sh
# Reproduce the certificate of structural_even/ (Erdos #132, even n = 2k).
set -e
cd "$(dirname "$0")"
python3 selftest.py
python3 search.py 3 200000 40 | tee certificate_k3.log
python3 search.py 4 200000 40 | tee certificate_k4.log
