# Erdos workspace workflow

How workers run jobs, use terminals and record submissions in this workspace.

## Layout

- `problems.yaml` - problem database (status, OEIS, tags...).
- `survey/` - survey material: cached pages (`pages/`), formal-conjectures
  checkout (`fc/`), notes and certificates.
- `<N>/` - working directory for problem N (sources, certificates, reports).
- `scripts/` - shared tooling (`run_job.sh`, `preflight_worker.sh`,
  `novelty_check.py`, `cleanup_repo.sh`); see `scripts/README.md`.
- `submissions.jsonl` - one JSON object per line for every known submission.

Some problem directories are active work owned by another agent (for example
`813/`). Read them if useful, but never edit or delete files there.

## Terminals

Policy:

- **One terminal per active task.** Do not open a terminal per command.
- **Close it when the task ends.** Idle terminals are noise and hide real work.
- **Long jobs go to the background with logs and a PID**, not into a permanent
  monitor. Use `scripts/run_job.sh`: it writes the log, `run.pid` and a
  manifest with exit code, duration and peak RSS.
- **No permanent monitors** (`watch`, endless `tail -f`, polling loops).
  Check a job by reading its log, its manifest or `run.pid` when you need to.
- If a terminal is stuck, close it and open a fresh one; do not keep typing into
  an unknown state.

## Running a job

```sh
cd erdos
scripts/preflight_worker.sh                 # PASS before real work
scripts/run_job.sh scripts/logs --name <label> --timeout 3600 -- <command...>
```

After it ends, read the manifest (`scripts/logs/<run_id>.manifest.json`) and
keep the log. A non-zero exit code is recorded, not hidden. Reproduce a run by
copying `argv` and `cwd` from its manifest.

## Novelty checks

Before claiming a new result on problem N, run:

```sh
python3 scripts/novelty_check.py N
```

It checks the cached page, `problems.yaml`, `survey/fc/`, the local `N/`
directory and `submissions.jsonl` for prior references. Online sources are
opt-in (`--online`, `--oeis QUERY`) and their absence is reported, never
invented.

## Submissions manifest (`submissions.jsonl`)

One JSON object per line (JSONL), append-only. Fields:

| field | type | meaning |
|---|---|---|
| `problem` | int | Erdos problem number |
| `slug` | string | submission slug (`/submission/<slug>`) |
| `claimed` | string | one-line summary of what was claimed |
| `date` | string or null | ISO date, only when it is actually known |
| `status` | string | `queued`, `published`, `rejected`, `withdrawn`... only when known |
| `verdict` | string or null | verdict text from the site, never guessed |
| `files` | array | paths relative to `erdos/` holding the evidence |

Rules:

- Never invent a verdict or a date. Unknown means `null` (or omit the key).
- Append new lines; do not rewrite history. Correct an entry with a new line
  that repeats the slug and updates the fields.
- Keep `claimed` to one line and make `files` point at real evidence
  (`response.html`, `body.txt`, certificates).

Example:

```json
{"problem": 813, "slug": "edxz4p", "claimed": "h(18)>=4 and h(n)=3 for 7<=n<=12.", "date": null, "status": "queued", "verdict": null, "files": ["813/response.html", "813/body.txt"]}
```

## Repo hygiene

- `erdos/.gitignore` covers caches and build products (`__pycache__/`, `*.pyc`,
  `*.pkl`, `*.o`, `logs/*.pid`...). Do not commit them.
- `scripts/cleanup_repo.sh` reports tracked junk in dry-run; `--apply` untracks
  it with `git rm --cached` and never deletes files from disk.
- Workers do not commit or push. The planner does. Keep changes inside your
  assigned scope.
