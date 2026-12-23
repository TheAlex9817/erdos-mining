#!/bin/bash
# Serial replay of the 56-module closure: one module at a time, lowest priority,
# waiting until MemAvailable >= 3500 MB before each module.
set -u
cd /home/alexis/erdos968-verify/replay
OUT=.lake/build/lib/lean
LOG=/home/alexis/erdos968-verify/build-logs
mkdir -p "$LOG" "$OUT"
export PATH=/home/alexis/.elan/toolchains/leanprover--lean4---v4.34.1/bin:$PATH
n=0; total=0
while read -r M; do
  n=$((n+1))
  P=${M//.//}
  SRC="$P.lean"; OLEAN="$OUT/$P.olean"
  mkdir -p "$(dirname "$OLEAN")"
  for i in $(seq 1 720); do
    avail=$(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo)
    [ "$avail" -ge 3500 ] && break
    sleep 5
  done
  start=$(date +%s)
  nice -n 19 lake env lean -o "$OLEAN" "$SRC" > "$LOG/$M.log" 2>&1
  rc=$?
  end=$(date +%s); dur=$((end-start)); total=$((total+dur))
  echo "[$n/56] $M rc=$rc ${dur}s (total ${total}s)" | tee -a /home/alexis/erdos968-verify/build-summary.log
  if [ $rc -ne 0 ]; then
    echo "FAILED: $M" | tee -a /home/alexis/erdos968-verify/build-summary.log
    exit 1
  fi
done < /home/alexis/erdos968-verify/module-order.txt
echo "ALL 56 MODULES OK (${total}s)" | tee -a /home/alexis/erdos968-verify/build-summary.log
