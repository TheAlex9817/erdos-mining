#!/usr/bin/env bash
# cleanup_repo.sh - list build junk tracked inside erdos/, optionally untrack it.
#
# DRY-RUN by default. Reports:
#   (a) tracked binaries / Python bytecode under erdos/
#   (b) tracked blobs larger than 20 MB
#   (c) a Paseo terminal hygiene reminder (terminals cannot be managed from bash)
#
# --apply only runs `git rm --cached` on (a). It never deletes files from disk
# and never touches the active work under erdos/813/. Big blobs from (b) are
# listed only, on purpose.

set -uo pipefail

usage() {
  cat <<'USAGE_EOF'
Usage: cleanup_repo.sh [--apply]

Without --apply (default) it only prints what it finds:
  (a) tracked binaries and Python bytecode under erdos/
  (b) tracked blobs larger than 20 MB
  (c) Paseo terminal hygiene reminder

--apply runs `git rm --cached` for (a) only. Files stay on disk and the
active work under erdos/813/ is never touched.
USAGE_EOF
}

apply=0
for arg in "$@"; do
  case "$arg" in
    --apply) apply=1 ;;
    -h|--help) usage; exit 0 ;;
    *) printf 'cleanup_repo: unknown argument: %s\n' "$arg" >&2; exit 64 ;;
  esac
done

script_dir=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
erdos_root=$(cd "$script_dir/.." && pwd)

if ! repo_root=$(git -C "$erdos_root" rev-parse --show-toplevel 2>/dev/null); then
  printf 'cleanup_repo: %s is not inside a git repository\n' "$erdos_root" >&2
  exit 1
fi

if [[ $erdos_root == "$repo_root" ]]; then
  erdos_rel=.
else
  erdos_rel=${erdos_root#"$repo_root"/}
fi

is_binary() {
  local f=$1 magic
  [[ -f $f ]] || return 1
  magic=$(head -c 4 "$f" 2>/dev/null | od -An -tx1 | tr -d ' \n')
  case "$magic" in
    7f454c46|feedface|feedfacf|cefaedfe|cffaedfe|cafebabe|4d5a*) return 0 ;;
  esac
  return 1
}

human_size() {
  if command -v numfmt >/dev/null 2>&1; then
    numfmt --to=iec --suffix=B "$1"
  else
    printf '%s bytes' "$1"
  fi
}

mode_label=$([[ $apply -eq 1 ]] && echo APPLY || echo DRY-RUN)
printf '=== cleanup_repo: %s (repository: %s) ===\n' "$mode_label" "$repo_root"
printf 'Erdos subtree: %s\n' "$erdos_rel"

# (a) tracked binaries / bytecode
candidates=()
while IFS=$'\t' read -r meta path; do
  [[ -n ${path:-} ]] || continue
  mode=${meta%% *}
  case "$path" in
    *.pyc|*.pyo|*.o|*.so|*.a|*.bin|*.exe|*.dll|*.dylib)
      candidates+=("$path")
      continue
      ;;
  esac
  if [[ $mode == 100755 ]] && is_binary "$repo_root/$path"; then
    candidates+=("$path")
  fi
done < <(git -C "$repo_root" ls-files -s -- "$erdos_rel")

printf '\n--- (a) tracked binaries / bytecode: %d ---\n' "${#candidates[@]}"
if ((${#candidates[@]})); then
  printf '  %s\n' "${candidates[@]}"
fi

# (b) tracked blobs > 20 MB
printf '\n--- (b) tracked blobs larger than 20 MB ---\n'
big=0
while IFS=$'\t' read -r meta path; do
  [[ -n ${path:-} ]] || continue
  size=$(awk '{print $4}' <<<"$meta")
  if [[ $size =~ ^[0-9]+$ ]] && ((size > 20 * 1024 * 1024)); then
    printf '  %10s  %s\n' "$(human_size "$size")" "$path"
    big=$((big + 1))
  fi
done < <(git -C "$repo_root" ls-tree -r -l HEAD -- "$erdos_rel")
((big == 0)) && printf '  (none)\n'

# (c) Paseo terminals
printf '\n--- (c) Paseo terminals ---\n'
printf '  Cannot be listed or closed from bash. Recommended: one terminal per active\n'
printf '  task, close terminals of finished tasks from the Paseo UI, and run long\n'
printf '  jobs in the background with logs + PID (scripts/run_job.sh) instead of a\n'
printf '  permanent monitor terminal.\n'

if ((apply)); then
  printf '\n--- applying: git rm --cached (files stay on disk) ---\n'
  removed=0
  skipped=0
  for path in "${candidates[@]}"; do
    case "$path" in
      "$erdos_rel"/813/*)
        printf '  SKIP (active 813 work): %s\n' "$path"
        skipped=$((skipped + 1))
        continue
        ;;
    esac
    if ! git -C "$repo_root" diff --quiet -- "$path" \
       || ! git -C "$repo_root" diff --cached --quiet -- "$path"; then
      printf '  SKIP (local changes): %s\n' "$path"
      skipped=$((skipped + 1))
      continue
    fi
    if git -C "$repo_root" rm --cached --quiet -- "$path"; then
      printf '  untracked (kept on disk): %s\n' "$path"
      removed=$((removed + 1))
    else
      printf '  ERROR: could not untrack %s\n' "$path"
      skipped=$((skipped + 1))
    fi
  done
  printf '  removed from index: %d, skipped: %d\n' "$removed" "$skipped"
else
  printf '\nDRY-RUN: nothing changed. Re-run with --apply to untrack (a) (files stay on disk).\n'
fi
