# Code in this package

All C code is single-threaded and compiled with `gcc -O3`.

- `run_extend.py` — CEGAR driver used for the search (run from scratch
  `/tmp/opencode/301`; it reads `work/clauses_k8_85.json` and keeps
  `work/state.json`). For each N=75..85 it tests `K=f(N-1)+1`, alternates
  Cadical195 SAT calls with k>=9 separation, and records witnesses / UNSAT.
- `sep_lib.py` — p-adic prefilter, cardinality kmax bound, exact-rational
  check of returned violations, and wrapper around `sep_mitm`.
- `sep_mitm.c` — hash-based meet-in-the-middle separation for one `a` and
  filtered `B`, k=KMIN..KMAX, exact `__int128` arithmetic scaled by
  `lcm(1..85)`. Derived from the prior package's `mitm3.c` with the lcm fixed
  to cover 85.
- `enumerate_edges.c` — preliminary C enumerator for k=4..8 violations used to
  build the search clause set (from prior package commit f09ab92).
- `gen_k23_clauses.py` — exact Python enumeration of k=2 and k=3 violations.
- `enum_exact.c` — independent exact enumerator for all k=2..8 violations
  using exact `__int128` r-term min/max bounds (no floating point). Used by
  `verify.py` to reproduce `results/clauses_k8_85.json` exactly.
- `verify_mitm_one.c` — independent sort-based exact MITM witness checker for
  one `a` and a prefiltered B set, k=KMIN..KMAX, exact integer interval bounds
  and sorted-array binary search.

The verifier `../verify.py` compiles `enum_exact.c` and `verify_mitm_one.c`
from this directory into `/tmp/opencode/301/verify_build` and runs them with
`nice -n 10`. PySAT (Python 3.14) was installed into
`/tmp/opencode/301/pylibs` for the search and verification solvers.
