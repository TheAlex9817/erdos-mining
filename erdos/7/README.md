# Erdos #7 - covering systems with odd moduli

Question (erdosproblems.com/7): does there exist a covering system of Z with
all moduli odd, distinct and > 1?

Status: OPEN.  This directory contains an exact bounded search (no witness
found; explicit finite families excluded) and rigorous lemmas.  The labelled
report is MINI-INFORME.md and the proofs are PROOFS.md.

## Layout

- src/oddcover.py      exact bitset backtracking, critical-set enumeration,
                       exhaustive verifier, brute force, self-test
- src/z3_cover.py      z3 encodings: inclusion-exclusion (`ie`) and direct
                       one-hot SAT (`direct`) for small lcm
- src/search_ie.py     sharded IE sweep over critical modulus sets
                       (incremental jsonl output, resumable by shard)
- src/resolve_unknowns.py  re-run timeout rows with a longer budget
- src/validate.py      cross-validation of the encodings against brute force
- src/certify.py       independent checks of counts and sweep results
- out/                 logs and jsonl result files
- PROOFS.md            rigorous lemmas (L1, L2, T3, C4, T5-T8, O9)
- MINI-INFORME.md      final report with PROBADO/EXACTO/... labels

## Requirements

python3 (standard library) and the z3 Python bindings.  z3 was already
present in this environment; nothing was installed.

## Reproduce

See "Como re-ejecutar" in MINI-INFORME.md.
