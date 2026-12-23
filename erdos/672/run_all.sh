#!/usr/bin/env bash
# Reproduce every computation in this directory (Erdos problem 672).
#
# Requirements: gcc or clang (C11; OpenMP optional), python3 (standard library
# only).  Runtime on 16 cores: about 12 min for the three exhaustive boxes,
# about 2 min for all verification steps.  `./run_all.sh --verify-only` skips
# the boxes and only re-runs the checks against the committed certificates.
set -euo pipefail
cd "$(dirname "$0")"

CC=${CC:-gcc}
BIN="${TMPDIR:-/tmp}/search672.$$"
trap 'rm -f "$BIN"' EXIT

$CC -O3 -march=native -fopenmp -std=c11 -o "$BIN" code/search672.c

mkdir -p certificates/runA certificates/runB certificates/runC logs
export VERIFY_QUIET=1

# 0. Fixed controls of the exact perfect-power decision routine.
"$BIN" selftest | tee logs/selftest.log

if [[ ${1:-} != --verify-only ]]; then
    # 1. Exhaustive boxes (see README for what each covers).
    "$BIN" box 10000000 16384 2 100 certificates/runA 2>&1 | tee logs/runA.log
    "$BIN" box 100000000 1024 2 100 certificates/runB 2>&1 | tee logs/runB.log
    "$BIN" box 10000000 16384 2 200 certificates/runC 2>&1 | tee logs/runC.log
else
    echo "verify-only: skipping the three exhaustive boxes" >&2
fi

# 2. Independent verification of every recorded hit and of the aggregate counts.
for r in A B C; do
    case $r in
        A) N=10000000;  D=16384 ;;
        B) N=100000000; D=1024  ;;
        C) N=10000000;  D=16384 ;;
    esac
    python3 code/verify672.py hits   "certificates/run$r/hits.txt" | tee "logs/verify_run${r}_hits.log"
    python3 code/verify672.py counts "certificates/run$r" "$N" "$D" | tee "logs/verify_run${r}_counts.log"
done

# 3. Exhaustive small boxes: the fast pruned C search against (a) the unpruned
#    Python reference and (b) the independent big-integer criterion.
for spec in "400 48 2 10" "150 12 2 40"; do
    set -- $spec                     # bash splits the words
    N=$1; D=$2; KMIN=$3; KMAX=$4
    OUT=$(mktemp -d "${TMPDIR:-/tmp}/erdos672box.XXXXXX")
    "$BIN" box "$N" "$D" "$KMIN" "$KMAX" "$OUT" >/dev/null 2>&1
    python3 code/search672.py  box "$N" "$D" "$KMIN" "$KMAX" > "$OUT/ref.txt"
    python3 code/verify672.py  box "$N" "$D" "$KMIN" "$KMAX" > "$OUT/bigint.txt"
    echo "box N=$N D=$D k=$KMIN..$KMAX hits=$(grep -c '^H' "$OUT/hits.txt")"
    diff <(grep '^H' "$OUT/hits.txt") <(grep '^H' "$OUT/ref.txt")    && echo "  C == unpruned Python reference"
    diff <(grep '^H' "$OUT/hits.txt") <(grep '^H' "$OUT/bigint.txt") && echo "  C == big-integer criterion"
    rm -rf "$OUT"
done 2>&1 | tee logs/verify_boxes.log

# 3b. One larger box against the unpruned reference only (the big-integer
#     criterion is too slow at this size; it is used in 3a instead).
{
    OUT=$(mktemp -d "${TMPDIR:-/tmp}/erdos672box.XXXXXX")
    "$BIN" box 2000 128 2 20 "$OUT" >/dev/null 2>&1
    python3 code/search672.py box 2000 128 2 20 > "$OUT/ref.txt"
    echo "box N=2000 D=128 k=2..20 hits=$(grep -c '^H' "$OUT/hits.txt")"
    diff <(grep '^H' "$OUT/hits.txt") "$OUT/ref.txt" && echo "  C == unpruned Python reference"
    rm -rf "$OUT"
} | tee -a logs/verify_boxes.log

# 4. Random APs in each box, decided by the big-integer criterion.
{
    python3 code/verify672.py sample 10000000  16384 2 100 200 672
    python3 code/verify672.py sample 100000000 1024  2 100 200 673
    python3 code/verify672.py sample 10000000  16384 2 200 200 674
} | tee logs/verify_samples.log

# 5. Exact counts of primitive APs beyond the certified height bounds for
#    k = 35..38 (erdosproblemaday.com/report/672), inside box B.
python3 code/verify672.py frontier 100000000 1024 35 13357343 | tee logs/frontier.log
python3 code/verify672.py frontier 100000000 1024 36 13750206 | tee -a logs/frontier.log
python3 code/verify672.py frontier 100000000 1024 37 47045881 | tee -a logs/frontier.log
python3 code/verify672.py frontier 100000000 1024 38 47045881 | tee -a logs/frontier.log

# 6. Cross-run overlap: A restricted to d <= 1024 must equal B restricted to
#    n <= 10^7 (both boxes share that rectangle).
{
    grep '^H' certificates/runA/hits.txt | awk '{ok=1; for(i=2;i<=4;i++){split($i,kv,"="); if(kv[1]=="d" && kv[2]>1024) ok=0} if(ok) print}' | LC_ALL=C sort > "${BIN}.A"
    grep '^H' certificates/runB/hits.txt | awk '{ok=1; for(i=2;i<=4;i++){split($i,kv,"="); if(kv[1]=="n" && kv[2]>10000000) ok=0} if(ok) print}' | LC_ALL=C sort > "${BIN}.B"
    echo "overlap A(d<=1024) lines: $(wc -l < "${BIN}.A")"
    echo "overlap B(n<=1e7) lines: $(wc -l < "${BIN}.B")"
    diff "${BIN}.A" "${BIN}.B" && echo "OVERLAP HITS IDENTICAL"
    rm -f "${BIN}.A" "${BIN}.B"
} | tee logs/overlap_check.log

echo "ALL CHECKS DONE"
