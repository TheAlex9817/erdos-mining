#!/bin/sh
# Reproduce the n = 9 certificate for Erdos #132.
# Requires only Python 3 (standard library).
set -e
cd "$(dirname "$0")"
python3 profiles_n9.py
python3 selftest.py
python3 test_gram9.py
python3 test_fm_n9.py
python3 control_nonagon.py
python3 decide_profiles.py | tee decide_all.log
