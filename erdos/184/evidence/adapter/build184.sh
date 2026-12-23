#!/bin/bash
# Serial replay of the CycleDecomposition import closure: one module at a time in
# import order, lowest priority, waiting until >=4 GB RAM is available.
set -u
export PATH=$HOME/.elan/toolchains/leanprover--lean4---v4.34.1/bin:$PATH
cd /home/alexis/erdos184-verify/replay
OUT=.lake/build/lib/lean
LOG=/home/alexis/erdos184-verify/build-logs
mkdir -p "$LOG"
n=0; total=0
{
echo "start $(date -u +%FT%TZ)"
while read -r M; do
  n=$((n+1))
  P=$(echo "$M" | tr '.' '/')
  SRC="$P.lean"; OLEAN="$OUT/$P.olean"
  mkdir -p "$(dirname "$OLEAN")"
  for i in $(seq 1 480); do
    avail=$(awk '/MemAvailable/{print int($2/1048576)}' /proc/meminfo)
    [ "$avail" -ge 4 ] && break
    sleep 5
  done
  start=$(date +%s)
  nice -n 19 lake env lean -o "$OLEAN" "$SRC" > "$LOG/$(basename "$M").log" 2>&1
  rc=$?
  end=$(date +%s); dur=$((end-start)); total=$((total+dur))
  echo "[$n/34] $M rc=$rc ${dur}s (total ${total}s)"
  if [ $rc -ne 0 ]; then echo "FAILED: $M"; echo "end $(date -u +%FT%TZ) rc=$rc"; exit 1; fi
done < /home/alexis/erdos184-verify/module-order.txt
echo "ALL 34 MODULES OK (${total}s)"
echo "end $(date -u +%FT%TZ) rc=0"
} >> /home/alexis/erdos184-verify/build-summary.log 2>&1
