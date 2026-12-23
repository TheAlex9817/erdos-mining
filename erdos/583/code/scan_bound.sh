#!/usr/bin/env bash
# Scan every connected 10-vertex graph (11,716,571 isomorphism classes from
# nauty geng) and verify, for each one, an explicit decomposition into at most
# ceil(10/2) = 5 simple paths.
#
# Pipeline per chunk i (geng's res/mod split):
#   geng -cq 10 i/JOBS | code/pathnum --at 5 | code/verify.py --require-bound
# The certificate stream of each chunk is kept only long enough to be hashed
# (SHA-256) and independently verified; the full streams are deleted.  A
# chunk is PASS only if the verifier exits 0 and its per-n count is recorded.
#
# Usage: JOBS=16 code/scan_bound.sh
# Artifacts: logs/n10_chunk_*.txt (verifier summaries), logs/n10_hashes.txt,
#            logs/n10_scan.log
set -u
cd "$(dirname "$0")/.."
JOBS=${JOBS:-16}
N=10
mkdir -p work logs
: > logs/n10_hashes.txt
: > logs/n10_scan.log
start=$(date +%s)
for i in $(seq 0 $((JOBS - 1))); do
  (
    geng -cq $N $i/$JOBS > work/n10_$i.g6
    code/pathnum --at $(( (N + 1) / 2 )) < work/n10_$i.g6 > work/n10_$i.certs
    sha256sum work/n10_$i.g6 work/n10_$i.certs > logs/n10_hashes_$i.txt
    python3 code/verify.py --require-bound < work/n10_$i.certs \
        > logs/n10_chunk_$i.txt 2> logs/n10_chunk_$i.err
    rc=$?
    echo "chunk $i verify_exit=$rc graphs=$(wc -l < work/n10_$i.g6) certs=$(wc -l < work/n10_$i.certs)" >> logs/n10_scan.log
    rm -f work/n10_$i.g6 work/n10_$i.certs
  ) &
done
wait
cat logs/n10_hashes_*.txt >> logs/n10_hashes.txt
end=$(date +%s)
echo "total wall seconds: $((end - start))" >> logs/n10_scan.log
grep -c 'verify_exit=0' logs/n10_scan.log || true
