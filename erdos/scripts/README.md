# Worker scripts (`erdos/scripts`)

Shared infrastructure for agents working in the Erdos workspace. Everything
needs only bash, coreutils and python3 (no third-party packages).

Quick start:

```sh
cd erdos
scripts/preflight_worker.sh
scripts/run_job.sh scripts/logs -- ./your_program --your-flags
```

## `run_job.sh` - reproducible job wrapper

```sh
scripts/run_job.sh <log_dir> [options] -- <command> [args...]
```

| option | meaning |
|---|---|
| `--timeout SECONDS` | terminate the job after SECONDS (exit code `124`) |
| `--threads N` | export `OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS`, `MKL_NUM_THREADS`, `NUMEXPR_NUM_THREADS` |
| `--name NAME` | label used in the log and manifest file names |
| `--dry-run` | print the resolved command/settings and run nothing |

Each run writes into `<log_dir>`:

- `<run_id>.log` - combined stdout/stderr, with a header (run id, UTC start,
  host, user, cwd, git SHA, exact command).
- `<run_id>.manifest.json` - `argv`, shell-quoted `command`, `cwd`, UTC
  `start_utc`/`end_utc`, `duration_ms`, `exit_code`, `timed_out`, `timeout_s`,
  `host` (hostname, user, nproc, NUMA nodes), `threads`, `git` (root, full and
  short SHA, dirty flag), `log_file`, `peak_rss_kb` and `peak_rss_human`.
- `<run_id>.time.txt` - raw GNU `time -v` statistics, when `/usr/bin/time` is
  available (this is where peak RSS comes from).
- `run.pid` - PID while the job is running; removed when it ends.

Examples:

```sh
# normal job, log everything
scripts/run_job.sh scripts/logs --name exhaustive -- ./search813 10 6 5 0

# bounded job using 4 threads
scripts/run_job.sh scripts/logs --timeout 3600 --threads 4 -- make -j4

# inspect without running
scripts/run_job.sh scripts/logs --dry-run -- ./trees_scan3 --selftest
```

The wrapper propagates the job's exit code (`124` on timeout). Run one job per
`log_dir` at a time: `run.pid` is a fixed name.

## `preflight_worker.sh` - environment check

Fast (< 5 s), read-only check used at the start of worker prompts:

```sh
scripts/preflight_worker.sh
```

It verifies that the cwd is inside an Erdos workspace (a parent directory has
`problems.yaml`), that a subdirectory is writable, and that `gcc`, `g++`,
`python3` and `node` exist. Every check prints `[PASS]` or `[FAIL]`; the last
line is `PASS: environment ready (...)` or `FAIL: N check(s) failed (...)`.
Exit code `0` = PASS, `1` = FAIL.

## `novelty_check.py` - read-only novelty check (F36)

```sh
python3 scripts/novelty_check.py <N> [--offline] [--online] [--oeis QUERY]
        [--cache-dir DIR] [--refresh] [--json]
```

Local sources, always checked:

- `survey/pages/<N>.txt` - cached problem page (title, last edit date, OEIS
  mention, claim notes).
- `survey/fc/` - formal-conjectures checkout: matches `<N>.lean` file names and
  `erdos_<N>` theorem names, and reports the checkout's git commit.
- `problems.yaml` - status, formal status, OEIS, tags for problem `<N>`.
- `<N>/` - submission slugs found in local files (`/submission/<slug>` and
  `submission <slug>`), with file:line provenance.
- `submissions.jsonl` - manifest entries for problem `<N>`.

Network sources are opt-in:

- `--online` fetches `https://erdosproblemaday.com/submissions` with a
  `Mozilla/5.0` User-Agent.
- `--oeis QUERY` queries the OEIS JSON API.

Successful responses are cached in `survey/webcache/` (or `--cache-dir`);
errors are never cached and never turned into invented data.

Exit codes: `0` = references found, `1` = none found, `2` = a requested source
was unavailable (network/HTTP error or unresolvable root; the local summary is
still printed). `--offline` is the default and cannot be combined with
`--online`/`--oeis`.

Examples:

```sh
python3 scripts/novelty_check.py 813              # local #813 check
python3 scripts/novelty_check.py 475 --offline    # same, explicit
python3 scripts/novelty_check.py 813 --online     # adds the submissions page
python3 scripts/novelty_check.py 813 --oeis A000055 --json
```

## `cleanup_repo.sh` - tracked build junk

```sh
scripts/cleanup_repo.sh            # dry-run (default)
scripts/cleanup_repo.sh --apply    # untrack, never delete
```

The dry-run lists (a) tracked binaries and Python bytecode under `erdos/`,
(b) tracked blobs larger than 20 MB, and (c) a reminder about Paseo terminals
(they cannot be listed or closed from bash). `--apply` only runs
`git rm --cached` for (a): files stay on disk, dirty files are skipped, and
`erdos/813/` (active work) is never touched. Big blobs from (b) are listed
only.

## Logs

Test and job logs live in `scripts/logs/`. PID files there match the
`logs/*.pid` rule in `erdos/.gitignore`; logs themselves are kept as evidence.
