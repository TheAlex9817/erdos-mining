# Erdős problem #588 — independent verification package

Source under verification: tokengr1nder/Erdos588 @ `b89ccc79836e967d0941ebc96a7d52ea11cf3a4d`
(Lean 4.35.0-rc2, Mathlib rev `065356127b1dc0016f66b7283ce0ce2c4055aa55`).

## Environment
- Clone: `/home/alexis/r588-verify` (shallow, partial clone filter blob:none)
- Toolchain: `leanprover/lean4:v4.35.0-rc2`
- `export PATH="$HOME/.elan/bin:$PATH"`
- Prebuilt Mathlib cache present in `.lake`; `lake exe cache get` NOT run.

## Commands run (one at a time, `-j` default single, `nice -n 19`)
- `lake build Submission.E101.Official` → exit 0 (4295 jobs) — see evidence/02-build-official.log
- `lake build Challenge` → exit 0 (2429 jobs, warning: Challenge.lean:86 uses sorry) — see evidence/03-build-challenge.log
- Axiom audit: `#print axioms Erdos588.erdos_588` → `[propext, Classical.choice, Quot.sound]` — see evidence/07-axiom-audit.txt
- Hygiene scan — see evidence/04-hygiene.txt
- Comparator: not runnable (no executable); direct statement/type check used — see evidence/05-comparator.txt
- `leanchecker`/`leanchecker-paranoid` available but `--fresh` NOT run (resource rules).

## Per-check results
| Check | Result |
|---|---|
| Source identity (HEAD) | b89ccc79836e967d0941ebc96a7d52ea11cf3a4d |
| Working tree | only `.lake/` untracked (build artifacts) |
| Module count | 90 Submission modules |
| Line count | 38,891 lines |
| Build Official | PASS (exit 0) |
| Build Challenge | PASS (exit 0; deliberate sorry warning) |
| Hygiene (Submission) | clean (no sorry/admit/axiom/native_decide/unsafe/implemented_by/@[extern]/opaque; only set_option + meta partial) |
| Axioms | exactly [propext, Classical.choice, Quot.sound] |
| Statement match vs FC e028240a | 4 fragments byte-identical (see 06-statement-match.txt) |
| Comparator executable | unavailable (recorded honestly) |
| leanchecker --fresh | NOT attempted (resource rules) |

## Limits
- `leanchecker --fresh` was not run per explicit resource rules.
- Comparator binary not present; only direct statement/type comparison performed.
- Negative controls are illustrative (pure-Lean), not against the full FC type.
- No push, no submission to erdosproblems.com.
