#!/bin/bash
# Serial replay of the OAI.Analysis.Littlewood.Main import closure:
# one module at a time in topological order, lowest priority, memory-gated.
set -u
W=/home/alexis/erdos1150-verify
P=$W/replay
OUT=$P/.lake/build/lib/lean
LOG=$W/build-logs
mkdir -p "$LOG" "$OUT"
export PATH=/home/alexis/.elan/toolchains/leanprover--lean4---v4.34.1/bin:$PATH
cd "$P"
n=0; total=0
while read -r M; do
  n=$((n+1))
  PTH=$(echo "$M" | tr '.' '/')
  SRC="$PTH.lean"; OLEAN="$OUT/$PTH.olean"
  mkdir -p "$(dirname "$OLEAN")"
  for i in $(seq 1 360); do
    avail=$(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo)
    [ "$avail" -ge 3500 ] && break
    sleep 5
  done
  start=$(date +%s)
  nice -n 19 lake env lean -DautoImplicit=false -o "$OLEAN" "$SRC" > "$LOG/$(basename "$M").log" 2>&1
  rc=$?
  end=$(date +%s); dur=$((end-start)); total=$((total+dur))
  echo "[$n/24] $M rc=$rc ${dur}s (total ${total}s)" | tee -a $W/build-summary.log
  if [ $rc -ne 0 ]; then echo "FAILED: $M" | tee -a $W/build-summary.log; exit 1; fi
done < $W/module-order.txt
echo "ALL 24 MODULES OK (${total}s)" | tee -a $W/build-summary.log
