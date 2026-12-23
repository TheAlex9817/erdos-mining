#!/usr/bin/env bash
# Complete degree case split for R_3(C_n) > N: for every partition
# r1 >= r2 >= r3 of N-1, fix the colours of the edges from vertex 0 so that
# r1 are red, then r2 blue, then r3 green.  Every colouring is equivalent
# to one of these cases (vertex + colour permutations), so UNSAT in every
# case proves UNSAT overall.  Each case logs its own DRAT proof and the
# drat-trim check.
#
# usage: run_degree_split.sh N n TIMEOUT_SECONDS
set -u
cd "$(dirname "$0")/.."
N=$1; n=$2; TMO=${3:-300}
OUT=logs/deg/${N}_${n}
mkdir -p "$OUT"
python3 - "$N" <<'EOF' > "$OUT/partitions.txt"
import sys
N = int(sys.argv[1])
for r1 in range(N - 1, -1, -1):
    for r2 in range(min(r1, N - 1 - r1), -1, -1):
        r3 = N - 1 - r1 - r2
        if r3 <= r2:
            print("%d,%d,%d" % (r1, r2, r3))
EOF
xargs -a "$OUT/partitions.txt" -P 16 -I{} sh -c \
  "python3 code/solve.py $N $n $OUT/{} --sym fixed:{} --timeout $TMO > $OUT/{}.out 2>&1"
echo "done"
