#!/usr/bin/env bash
# run_job.sh - reproducible wrapper for long-running Erdos jobs.
#
# Usage:
#   scripts/run_job.sh <log_dir> [options] -- <command> [args...]
#
# Options (before the "--"):
#   --timeout SECONDS   terminate the job after SECONDS (exit code 124)
#   --threads N         export OMP/OpenBLAS/MKL/NUMEXPR thread limits
#   --name NAME         label included in the log and manifest names
#   --dry-run           print the resolved command and settings, run nothing
#   -h, --help          show this help
#
# Output in <log_dir>:
#   <run_id>.log             combined stdout/stderr of the job
#   <run_id>.manifest.json   UTC times, host, user, git SHA, exact command,
#                            duration, exit code, peak RSS, CPU/NUMA counts
#   <run_id>.time.txt        raw GNU time statistics (when available)
#   run.pid                  PID while the job runs (removed when it ends)
#
# Requires bash and coreutils. Peak RSS is recorded only when GNU
# /usr/bin/time is available.

set -uo pipefail

prog=${0##*/}

usage() {
  cat <<'USAGE_EOF'
Usage: run_job.sh <log_dir> [options] -- <command> [args...]

Wrap one job run and record a reproducible manifest next to its log.

Options:
  --timeout SECONDS   terminate the job after SECONDS (exit code 124)
  --threads N         export OMP/OpenBLAS/MKL/NUMEXPR thread limits
  --name NAME         label included in the log and manifest names
  --dry-run           print the resolved command and settings, run nothing
  -h, --help          show this help

Examples:
  scripts/run_job.sh scripts/logs -- ./search813 10 6 5 0
  scripts/run_job.sh scripts/logs --timeout 60 --threads 4 -- make -j4
  scripts/run_job.sh scripts/logs --dry-run -- ./trees_scan3 --selftest
USAGE_EOF
}

json_str() {
  local s=$1
  s=${s//\\/\\\\}
  s=${s//\"/\\\"}
  s=${s//$'\n'/\\n}
  s=${s//$'\r'/\\r}
  s=${s//$'\t'/\\t}
  printf '"%s"' "$s"
}

json_or_null() {
  if [[ -n ${1:-} ]]; then json_str "$1"; else printf 'null'; fi
}

json_argv() {
  local first=1 a
  for a in "$@"; do
    (( first )) || printf ', '
    first=0
    json_str "$a"
  done
}

shell_quote_argv() {
  local out="" a q
  for a in "$@"; do
    printf -v q '%q' "$a"
    out+=${out:+ }$q
  done
  printf '%s' "$out"
}

human_duration() {
  awk -v ms="$1" 'BEGIN{
    s = ms / 1000
    if (s < 60) printf "%.3fs", s
    else if (s < 3600) printf "%dm%02ds", int(s/60), int(s%60)
    else printf "%dh%02dm%02ds", int(s/3600), int(s%3600/60), int(s%60)
  }'
}

human_size_kb() {
  awk -v kb="$1" 'BEGIN{
    if (kb < 1024) printf "%d KB", kb
    else if (kb < 1024*1024) printf "%.1f MB", kb/1024
    else printf "%.2f GB", kb/1024/1024
  }'
}

log_dir=""
timeout_s=""
threads=""
dry_run=0
name=""

while (($#)); do
  case "$1" in
    --timeout) timeout_s=${2:?--timeout needs a value}; shift 2 ;;
    --threads) threads=${2:?--threads needs a value}; shift 2 ;;
    --name)    name=${2:?--name needs a value}; shift 2 ;;
    --dry-run) dry_run=1; shift ;;
    -h|--help) usage; exit 0 ;;
    --)        shift; break ;;
    -*)        printf '%s: unknown option: %s\n' "$prog" "$1" >&2; usage >&2; exit 64 ;;
    *)
      if [[ -z $log_dir ]]; then log_dir=$1; shift
      else printf '%s: unexpected argument %q (put the command after --)\n' "$prog" "$1" >&2; exit 64
      fi
      ;;
  esac
done

if [[ -z $log_dir || $# -eq 0 ]]; then
  usage >&2
  exit 64
fi

cmd=("$@")

if [[ -n $timeout_s && ! $timeout_s =~ ^[0-9]+([.][0-9]+)?$ ]]; then
  printf '%s: --timeout must be a number of seconds\n' "$prog" >&2; exit 64
fi
if [[ -n $threads && ! $threads =~ ^[1-9][0-9]*$ ]]; then
  printf '%s: --threads must be a positive integer\n' "$prog" >&2; exit 64
fi

host=$(hostname 2>/dev/null || uname -n)
user=$(id -un)
cpus=$(nproc 2>/dev/null || true)
numa=$(ls -d /sys/devices/system/node/node* 2>/dev/null | wc -l)

git_root=""; git_sha=""; git_short=""
if git_root=$(git -C "$PWD" rev-parse --show-toplevel 2>/dev/null); then
  git_sha=$(git -C "$PWD" rev-parse HEAD 2>/dev/null || true)
  git_short=$(git -C "$PWD" rev-parse --short HEAD 2>/dev/null || true)
fi

if (( dry_run )); then
  printf 'dry-run: no command executed\n'
  printf '  cwd:      %s\n' "$PWD"
  printf '  log_dir:  %s\n' "$log_dir"
  printf '  command:  %s\n' "$(shell_quote_argv "${cmd[@]}")"
  printf '  timeout:  %s\n' "${timeout_s:-none}"
  printf '  threads:  %s\n' "${threads:-unchanged (OMP_NUM_THREADS=${OMP_NUM_THREADS:-unset})}"
  printf '  git:      %s\n' "${git_short:-not a git repository}"
  exit 0
fi

if ! mkdir -p "$log_dir"; then
  printf '%s: cannot create log directory: %s\n' "$prog" "$log_dir" >&2
  exit 1
fi

if [[ -n $timeout_s ]] && ! command -v timeout >/dev/null 2>&1; then
  printf '%s: --timeout requested but the timeout utility is not available\n' "$prog" >&2
  exit 64
fi

if [[ -n $threads ]]; then
  export OMP_NUM_THREADS=$threads
  export OPENBLAS_NUM_THREADS=$threads
  export MKL_NUM_THREADS=$threads
  export NUMEXPR_NUM_THREADS=$threads
fi

start_utc=$(date -u +%Y-%m-%dT%H:%M:%SZ)
start_ns=$(date +%s%N)
stamp=$(date -u +%Y%m%dT%H%M%SZ)
run_id=$stamp
[[ -n $name ]] && run_id+=_${name//[^A-Za-z0-9._-]/_}
run_id+=_$$

log_file=$log_dir/$run_id.log
manifest=$log_dir/$run_id.manifest.json
stats_file=$log_dir/$run_id.time.txt

{
  printf '# run_job.sh run_id=%s\n' "$run_id"
  printf '# started=%s host=%s user=%s\n' "$start_utc" "$host" "$user"
  printf '# cwd=%s\n' "$PWD"
  printf '# git=%s\n' "${git_short:-none}"
  printf '# command: %s\n\n' "$(shell_quote_argv "${cmd[@]}")"
} > "$log_file"

runner=()
if [[ -x /usr/bin/time ]] && /usr/bin/time -v true >/dev/null 2>&1; then
  runner+=(/usr/bin/time -v -o "$stats_file")
else
  stats_file=""
fi
if [[ -n $timeout_s ]]; then
  runner+=(timeout --signal=TERM --kill-after=5 "$timeout_s")
fi
runner+=("${cmd[@]}")

"${runner[@]}" >> "$log_file" 2>&1 &
pid=$!
printf '%s\n' "$pid" > "$log_dir/run.pid"

child=$pid
on_signal() {
  printf '# run_job.sh: signal received, forwarding TERM to %s\n' "$child" >> "$log_file"
  kill -TERM "$child" 2>/dev/null || true
}
trap on_signal INT TERM HUP

wait "$pid"
rc=$?

trap - INT TERM HUP

end_ns=$(date +%s%N)
end_utc=$(date -u +%Y-%m-%dT%H:%M:%SZ)
duration_ms=$(( (end_ns - start_ns) / 1000000 ))
duration_human=$(human_duration "$duration_ms")

if [[ $(cat "$log_dir/run.pid" 2>/dev/null) == "$pid" ]]; then
  rm -f "$log_dir/run.pid"
fi

timed_out=false
if [[ -n $timeout_s ]] && { [[ $rc -eq 124 ]] || [[ $rc -eq 137 ]]; }; then
  timed_out=true
fi

peak_rss_kb=""
peak_rss_human=""
if [[ -n $stats_file && -f $stats_file ]]; then
  peak_rss_kb=$(awk -F: '/Maximum resident set size/ {gsub(/ /,"",$2); print $2}' "$stats_file")
  [[ -n $peak_rss_kb ]] && peak_rss_human=$(human_size_kb "$peak_rss_kb")
fi

git_dirty=null
if [[ -n $git_root ]]; then
  if [[ -n $(git -C "$PWD" status --porcelain 2>/dev/null) ]]; then git_dirty=true; else git_dirty=false; fi
fi

{
  printf '{\n'
  printf '  "run_id": %s,\n' "$(json_str "$run_id")"
  printf '  "argv": [%s],\n' "$(json_argv "${cmd[@]}")"
  printf '  "command": %s,\n' "$(json_str "$(shell_quote_argv "${cmd[@]}")")"
  printf '  "cwd": %s,\n' "$(json_str "$PWD")"
  printf '  "start_utc": %s,\n' "$(json_str "$start_utc")"
  printf '  "end_utc": %s,\n' "$(json_str "$end_utc")"
  printf '  "duration_ms": %s,\n' "$duration_ms"
  printf '  "duration_human": %s,\n' "$(json_str "$duration_human")"
  printf '  "exit_code": %s,\n' "$rc"
  printf '  "timed_out": %s,\n' "$timed_out"
  printf '  "timeout_s": %s,\n' "$(json_or_null "$timeout_s")"
  printf '  "host": {"hostname": %s, "user": %s, "nproc": %s, "numa_nodes": %s},\n' \
    "$(json_str "$host")" "$(json_str "$user")" "$(json_or_null "$cpus")" "$(json_or_null "$numa")"
  printf '  "threads": {"OMP_NUM_THREADS": %s},\n' "$(json_or_null "${OMP_NUM_THREADS:-}")"
  printf '  "git": {"root": %s, "sha": %s, "short": %s, "dirty": %s},\n' \
    "$(json_or_null "$git_root")" "$(json_or_null "$git_sha")" "$(json_or_null "$git_short")" "$git_dirty"
  printf '  "log_file": %s,\n' "$(json_str "$log_file")"
  printf '  "stats_file": %s,\n' "$(json_or_null "$stats_file")"
  printf '  "peak_rss_kb": %s,\n' "${peak_rss_kb:-null}"
  printf '  "peak_rss_human": %s\n' "$(json_or_null "$peak_rss_human")"
  printf '}\n'
} > "$manifest"

printf 'run_job: exit=%s duration=%s\n' "$rc" "$duration_human"
printf '  log:      %s\n' "$log_file"
printf '  manifest: %s\n' "$manifest"

exit "$rc"
