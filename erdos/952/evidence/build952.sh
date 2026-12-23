#!/bin/bash
# Serial build of the GaussianMoat closure, one module at a time in topological order.
# Memory guard: before each module wait until MemAvailable >= 3500 MB.
set -u
export PATH=$HOME/.elan/toolchains/leanprover--lean4---v4.34.1/bin:$PATH
cd /home/alexis/erdos952-verify/replay
LOG=${1:-/home/alexis/erdos952-verify/logs/build-main.log}
: > "$LOG"
wait_mem() {
  while :; do
    avail=$(awk '/MemAvailable/{print $2}' /proc/meminfo)
    [ "$avail" -ge 3500000 ] && break
    echo "waiting for memory: MemAvailable=${avail}kB < 3500000kB $(date -u +%FT%TZ)" >> "$LOG"
    sleep 20
  done
}
start=$(date -u +%FT%TZ)
echo "start: $start" >> "$LOG"
fail=0
total=0
while read -r mod; do
  [ -z "$mod" ] && continue
  wait_mem
  t0=$(date +%s)
  nice -n 10 lake build "+$mod" >> "$LOG" 2>&1
  rc=$?
  t1=$(date +%s)
  echo "[$((t1-t0))s rc=$rc] $mod" >> "$LOG"
  total=$((total + t1 - t0))
  if [ $rc -ne 0 ]; then fail=$rc; break; fi
done < /home/alexis/erdos952-verify/module-order.txt
echo "exit: $fail" >> "$LOG"
echo "end: $(date -u +%FT%TZ)" >> "$LOG"
echo "summed module seconds: $total" >> "$LOG"
exit $fail
