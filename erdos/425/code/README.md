# Code provenance

- `decision.cpp`: new independent decision search written for this extension (pattern-family enumeration + incremental product-hash backtracking over the core).
- `coremax.cpp`: new core-maximum search used to certify V0(96)=11 and V0(100)=12.
- `chain_from83.cpp`: copy of `prior/chain.cpp` (Program 1 from the 2026-12-24 submission package, DOI 10.5281/zenodo.25586694) modified only to resume from the logged n=83 state (Gp values and witness) started at n=84.
- `prior/`: unmodified programs from the same Zenodo package, included for attribution/reference: `chain.cpp`, `families.cpp`, `minrel.cpp`, `third.cpp`, `brute.cpp`, `brute_r.cpp`, `lemmas.py`, `small.py`, `check_witnesses.py`, `tables.py`.

Build examples are in the top-level README.md.
