#!/bin/bash
# One serial compile with the memory guard: wait until MemAvailable >= 5000 MB.
# Usage: compile.sh <Module.Name> [extra lean args...]
set -u
cd /home/alexis/erdos968-verify/replay
export PATH=/home/alexis/.elan/toolchains/leanprover--lean4---v4.34.1/bin:$PATH
MOD="$1"; shift
for i in $(seq 1 720); do
  avail=$(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo)
  [ "$avail" -ge 5000 ] && break
  sleep 5
done
avail=$(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo)
echo "[$(date -u +%FT%TZ)] compiling $MOD (MemAvailable ${avail} MB)"
P=${MOD//.//}
mkdir -p ".lake/build/lib/lean/$(dirname "$P")"
nice -n 19 lake env lean -o ".lake/build/lib/lean/$P.olean" "$P.lean" "$@"
rc=$?
echo "[$(date -u +%FT%TZ)] $MOD rc=$rc"
exit $rc
