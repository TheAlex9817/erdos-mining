#!/usr/bin/env bash
# preflight_worker.sh - fast (< 5 s) environment check for Erdos workers.
#
# Verifies:
#   1. the current directory is inside an Erdos workspace (a parent has problems.yaml)
#   2. a subdirectory of that workspace is writable
#   3. gcc, g++, python3 and node are on PATH
#
# Exit code: 0 = PASS, 1 = FAIL. Every failed check is printed with [FAIL].

set -uo pipefail

start_ns=$(date +%s%N)
failures=0

pass() { printf '[PASS] %s\n' "$*"; }
fail() { printf '[FAIL] %s\n' "$*"; failures=$((failures + 1)); }
info() { printf '[INFO] %s\n' "$*"; }

# 1. Locate the Erdos root by walking up from the cwd.
cwd=$PWD
root=""
dir=$cwd
while :; do
  if [[ -f $dir/problems.yaml ]]; then root=$dir; break; fi
  [[ $dir == / ]] && break
  dir=$(dirname "$dir")
done

if [[ -n $root ]]; then
  pass "cwd inside Erdos workspace: $cwd (root: $root)"
else
  fail "cwd is not inside an Erdos workspace (no problems.yaml in $cwd or any parent)"
fi

# 2. Writable subdirectory (never leaves a file behind).
if [[ -n $root ]]; then
  probe_dir=$root/scripts
  [[ -d $probe_dir ]] || probe_dir=$root
  if tmp=$(mktemp "$probe_dir/.preflight.XXXXXX" 2>/dev/null); then
    pass "subdirectory is writable: $probe_dir"
    rm -f "$tmp"
  else
    fail "cannot write to a subdirectory of $root ($probe_dir)"
  fi
fi

# 3. Required toolchain.
for tool in gcc g++ python3 node; do
  if path=$(command -v "$tool" 2>/dev/null); then
    pass "tool available: $tool ($path)"
  else
    fail "tool missing: $tool"
  fi
done

# Optional tools are informational only.
optional=""
for tool in make git timeout curl z3; do
  if command -v "$tool" >/dev/null 2>&1; then optional+="$tool "; fi
done
[[ -n $optional ]] && info "optional tools present: ${optional% }"

end_ns=$(date +%s%N)
elapsed_ms=$(( (end_ns - start_ns) / 1000000 ))
if (( elapsed_ms > 5000 )); then
  info "WARNING: preflight took ${elapsed_ms} ms (budget is 5000 ms)"
fi

if (( failures == 0 )); then
  printf 'PASS: environment ready (%s ms)\n' "$elapsed_ms"
  exit 0
else
  printf 'FAIL: %d check(s) failed (%s ms)\n' "$failures" "$elapsed_ms"
  exit 1
fi
