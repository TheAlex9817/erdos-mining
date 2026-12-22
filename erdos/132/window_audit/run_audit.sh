#!/bin/sh
# Audit driver for erdos/132/window_audit.
# Rebuilds the instrumented engine, regenerates the 128-case certificate,
# verifies it, and checks that corrupted copies are rejected.
#     sh run_audit.sh
set -e
cd "$(dirname "$0")"

echo "== 1. build =="
gcc -O2 -fopenmp -o lensc_audit lensc_audit.c

echo "== 2. certificate for the 128 cases (single thread: deterministic) =="
./lensc_audit search ../window_close/cases_undecided.txt \
    4 11 11 11 11 200000 40 1 -1 1 0 cert_128.txt reasons_128.txt

echo "== 3. independent verifier on the good certificate (must ACCEPT) =="
python3 verify_cert.py ../window_close/cases_undecided.txt cert_128.txt

echo "== 4. adversarial: corrupted copies (must all be REJECTED) =="
python3 corrupt_cert.py cert_128.txt corrupted
for f in corrupted/bad_reason.txt corrupted/bad_box.txt corrupted/bad_drop.txt; do
    echo "-- $f"
    if python3 verify_cert.py ../window_close/cases_undecided.txt "$f"; then
        echo "FAIL: corrupted certificate accepted"; exit 1
    fi
done

echo "== 5. cross-checks =="
sha256sum cert_128.txt
echo "== AUDIT DONE =="
