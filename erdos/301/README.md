# Erdős #301 / OEIS A390394 — exact f(n) for n = 75..85

**First-ruby computational package. Label: PARTIAL.**

For `f(N) = max |A|` over `A ⊆ {1,...,N}` containing no solution to
`1/a = 1/b_1 + ... + 1/b_k` with distinct `a,b_1,...,b_k ∈ A` (k ≥ 2), this
package certifies the exact finite values

| n | 75 | 76 | 77 | 78 | 79 | 80 | 81 | 82 | 83 | 84 | 85 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| f(n) | 55 | 56 | 56 | 56 | 57 | 58 | 59 | 60 | 61 | 61 | 62 |

Explicit extremal sets for every n are in `results/table.tsv` (17–85 values per
row, all checked directly by the independent verifier). The values for
n = 73, 74 come from OEIS A390394 (`a(73)=54`, `a(74)=55`); f(75)=55 is the
verified other-player frontier (submission `sa0bzi`, David Balsa, 2026-12-24).
The new exact values in this package are **f(76)..f(85)**. No asymptotic
statement, no value beyond n=85, and no complete solution of problem #301 are
claimed.

## Method

1. **Violations as clauses.** A violation `(a,b_1,...,b_k)` is a genuine
   forbidden set iff `1/a = Σ 1/b_i` with distinct `a < b_i ≤ 85`. Since
   `Σ 1/b_i ≥ k/N`, a k-term violation in `[1,N]` has `a ≤ N/k`; in particular
   k ≥ 9 requires `a ≤ N/9`. All violations with k = 2..8 in `[1,85]` were
   enumerated exactly: **34,066 clauses** (k=2:49, k=3:175, k=4:477, k=5:1321,
   k=6:3425, k=7:8514, k=8:20105). They are stored in
   `results/clauses_k8_85.json`.
2. **CEGAR over SAT.** Variables x_v (v ∈ A); every violation e gives the
   clause `∨_{x∈e} ¬x`; cardinality `|A| ≥ K` is encoded by a sequential
   counter. Search solver: Cadical195 (PySAT). Each SAT model A is tested for
   k ≥ 9 violations by a separation oracle: for each a ∈ A with a ≤ N/9, a
   hash-based meet-in-the-middle search over subsets of A∩(a,N] summing to 1/a
   (exact `__int128` arithmetic scaled by `lcm(1..85)`), after a p-adic
   prefilter. Any found violation is re-checked with exact rationals and added
   as a new clause. SAT with no violation gives a witness; UNSAT gives the
   upper bound. Across n=75..85 the search discovered **101** k≥9 clauses
   (`results/cuts_ge9.json`).
3. **Increment control.** Deleting n from a valid set shows
   `f(n) ≤ f(n-1)+1`, and a witness in `[n-1]` remains valid in `[n]`. Starting
   from f(74)=55, each n=75..85 only needed the test `K = f(n-1)+1`: feasible
   witness ⇒ f(n)=K; UNSAT ⇒ f(n)=f(n-1). Per-n iterations, times and clause
   counts are in `results/cegar_summary.json` and `logs/cegar_run.log`.
4. **P-adic prefilter lemma.** For a solution `1/a = Σ_{b∈S} 1/b`
   (S ⊆ B), if some `b∈B` has `v_p(b) > v_p(a)` and `v_p(b) > v_p(b')` for all
   other `b'∈B`, then `b∉S`: after multiplying by `L=lcm(1..85)`, the term
   `L/b` would be the unique term of its p-adic valuation and could not cancel.
   Remove such b and iterate. This is sound and reduced separation of the
   N=75 witness from >300 s to ~3.6 s. It is proved in the package notes and
   exhaustively tested on N0=12 (`verify.py`, 4095 (a,B) cases, 0 failures).

## Verification

`verify.py` is an independent standard-library + PySAT verification script
(it recompiles the C helpers `code/enum_exact.c` and
`code/verify_mitm_one.c` from source into `/tmp/opencode/301/verify_build`).
Run under Python 3.14 with PySAT at `/tmp/opencode/301/pylibs`:

```bash
cd /home/alexis/Documentos/git/General/erdos/301
nice -n 10 python3.14 -B verify.py
```

It checks, and `logs/verify_output.txt` records all checks passing
(`VERIFY: OK`, 65 lines, 444.2 s wall):

- all 34,066 k≤8 clauses and 101 k≥9 cuts are genuine (exact scaled-integer
  equality); an independent exact C enumerator (`enum_exact.c`, no floating
  point) reproduces the entire k≤8 clause set (4.9 s);
- every witness has the claimed size, lies in `[1,n]`, avoids all stored
  clauses, and has no k≥9 violation by an independent **sort-based** exact
  MITM (different code path from the search hash-MITM) after the prefilter;
- the p-adic prefilter is sound on exhaustive small instances (N0=12);
- for every n=75..85 the clause set with `|A| ≥ f(n)+1` is **UNSAT** under
  Glucose3, a different SAT solver from the search's Cadical195 (lock-step
  times are in the log; the verifier's clause set uses all genuine clauses
  with max ≤ n);
- monotonicity `f(n-1) ≤ f(n) ≤ f(n-1)+1`, frontier agreement with OEIS
  a(73)=54, a(74)=55 and `sa0bzi` f(75)=55;
- positive and negative controls for clause genuineness, MITM detection and
  clause-subset rejection.

**What is proved, and how.** Each table value is a computationally certified
lower bound (explicit witness) together with a computationally certified upper
bound: every clause ever added is a verified genuine violation, so any feasible
set satisfies all of them; UNSAT at size f(n)+1 therefore rules out larger
feasible sets. This is a finite computer-assisted search result, not a formal
Lean/DRAT proof; the UNSAT side still depends on the correctness of the SAT
solvers (two independent solvers used). The p-adic prefilter is a mathematical
lemma with an exhaustive small-case test, not a formalization.

## Frontier / context (fetched 2026-12-25 UTC)

- **OEIS A390394** <https://oeis.org/A390394>, b-file
  <https://oeis.org/A390394/b390394.txt>: 74 terms, ending `a(74)=55`.
  Comments record a(39)-a(60) by ILP with lazy constraints and a(73)=54,
  a(74)=55 by p-adic non-cancellability. (Hashes in
  `logs/frontier_fetch.txt`; excerpts in `logs/frontier_summary.txt`.)
- **erdosproblems.com/301** <https://www.erdosproblems.com/301>: statement and
  known bounds (lower `N/2`, upper `25/28+o(1)`; a claimed `179/240+o(1)`
  upper bound listed under recent developments).
- **erdosproblemaday.com/problem/301**
  <https://erdosproblemaday.com/problem/301>: OPEN; submission `sa0bzi`
  (David Balsa, 2026-12-24, VERIFIED)
  <https://erdosproblemaday.com/submission/sa0bzi> gives f(73)=54, f(74)=55,
  **f(75)=55**, with repo
  <https://github.com/davidbp87-droid/erdos-301-exact-f73-f75> (commit
  `f09ab92`). That prior value is credited, not claimed as new.
- **mathmining.xyz** <https://mathmining.xyz>: embedded RAW snapshot has 1712
  rows; problem 301 rows are only other players (`sa0bzi` VERIFIED, `hpvvyy`
  PARTIAL, `bt5932` VERIFIED, `a2mxfv` VERIFIED); problem 301 is **not** in
  NOORIG and there is **no** `thealex9817` row for problem 301, so no existing
  our ruby. Details in `logs/frontier_summary.txt`.
- Prior package inspected (cloned in scratch, commit `f09ab92`): it supplies
  the `edges.c` enumeration code and the original hash-MITM idea; this package
  independently regenerated the clause set, ran a fresh CEGAR search from
  scratch cuts, and independently re-verified everything. Novelty of
  f(76)..f(85) is relative to the fetched sources only; no exhaustive
  literature search was done.

## Files

```
301/
├── README.md
├── body.txt                  # submission text, ends claim=partial
├── verify.py                 # independent verifier
├── manifest.sha256
├── code/
│   ├── README.md
│   ├── run_extend.py         # CEGAR driver
│   ├── sep_lib.py            # p-adic prefilter + separation wrapper
│   ├── sep_mitm.c            # hash MITM separation (k>=9, lcm(1..85))
│   ├── enumerate_edges.c     # k=4..8 enumerator (prior edges.c)
│   ├── gen_k23_clauses.py    # k=2,3 enumerator
│   ├── enum_exact.c          # independent exact k<=8 enumerator
│   └── verify_mitm_one.c     # independent sort-based exact MITM verifier
├── logs/
│   ├── commands.txt
│   ├── frontier_fetch.txt, frontier_urls.txt, frontier_summary.txt
│   ├── clause_enumeration.txt
│   ├── cegar_run.log
│   ├── verify_output.txt, verify_resources.txt
└── results/
    ├── table.tsv             # n, f(n), explicit extremal set
    ├── clauses_k8_85.json    # 34,066 genuine k<=8 violations
    ├── cuts_ge9.json         # 101 genuine k>=9 cuts
    ├── cegar_summary.json
    └── oeis_b390394.txt      # fetched OEIS b-file (74 terms)
```

## Resource notes

All computation was single-threaded under `nice -n 10` (separation and
verification subprocesses used `nice -n 10`; the background CEGAR parent was
`renice`d to 10 shortly after launch). Peak RSS observed for verification was
about 63 MB; separation used under 250 MB; no file exceeds 100 MB.

`claim=partial`
