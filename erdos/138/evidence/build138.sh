#!/bin/bash
# Serial replay: one module at a time in import order, lowest priority.
set -u
cd /home/alexis/erdos138-verify/replay
OUT=.lake/build/lib/lean
LOG=/home/alexis/erdos138-verify/build-logs
mkdir -p "$LOG"
n=0; total=0
while read -r M; do
  n=$((n+1))
  P=$(echo "$M" | tr '.' '/')
  SRC="$P.lean"; OLEAN="$OUT/$P.olean"
  mkdir -p "$(dirname "$OLEAN")"
  # wait for at least 4 GB free memory
  for i in $(seq 1 240); do
    avail=$(awk '/MemAvailable/{print int($2/1048576)}' /proc/meminfo)
    [ "$avail" -ge 4 ] && break
    sleep 5
  done
  start=$(date +%s)
  nice -n 19 ~/.elan/toolchains/leanprover--lean4---v4.34.1/bin/lake env lean -o "$OLEAN" "$SRC" > "$LOG/$(basename "$M").log" 2>&1
  rc=$?
  end=$(date +%s); dur=$((end-start)); total=$((total+dur))
  echo "[$n/115] $M rc=$rc ${dur}s (total ${total}s)" | tee -a /home/alexis/erdos138-verify/build-summary.log
  if [ $rc -ne 0 ]; then echo "FAILED: $M" | tee -a /home/alexis/erdos138-verify/build-summary.log; exit 1; fi
done < /home/alexis/erdos138-verify/module-order.txt
echo "ALL 115 MODULES OK (${total}s)" | tee -a /home/alexis/erdos138-verify/build-summary.log
