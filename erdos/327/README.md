# Erdős #327 — MathMining first-ruby computational package

**Label: PARTIAL (`claim=partial`).**  This package extends OEIS
**A398582** (Erdős problem #327, variant `x+y ∤ 2xy`) by **25 new exact
terms**, from the published b-file frontier `n = 1200` (`a(1200) = 829`)
through `n = 1225`.

## Result

New values `a(1201..1225)`:

```
n    1201 1202 1203 1204 1205 1206 1207 1208 1209 1210 1211 1212 1213
a(n)  830  831  832  832  833  833  834  835  836  836  837  837  838

n    1214 1215 1216 1217 1218 1219 1220 1221 1222 1223 1224 1225
a(n)  839  839  840  841  841  842  842  842  842  843  843  843
```

Equivalently deltas from `n=1201` are
`+1,+1,+1,0,+1,0,+1,+1,+1,0,+1,0,+1,+1,0,+1,+1,0,+1,0,0,0,+1,0,0`.
All are **exact** values (not merely lower bounds) for the sequence
`a(n) = max |S|, S⊆{1,...,n}, distinct x,y∈S ⇒ (x+y) ∤ 2xy` (OEIS A398582).
No extension of A384927 beyond its published `n=5000` or of A398691
beyond `n=1200` is claimed here.

## Definition and frontier checked live (2026-12-25)

- Erdős problem #327: https://www.erdosproblems.com/327 and
  https://erdosproblems.com/forum/discuss/327. First variant forbids
  `(x+y) | xy`; second forbids `(x+y) | 2xy`.
- OEIS A384927: `(x+y) ∤ xy`; b-file n=1..5000, `a(5000)=3528`.
- OEIS A398582: `(x+y) ∤ 2xy`; b-file n=1..1200, `a(1200)=829`
  (OEIS comment: n≤1200 obtained by exact integer programming, zero MIP gap).
- OEIS A398691: same condition with `n ∈ S`; b-file n=1..1200; running
  maximum equals A398582 on all 1200 published terms.
- MathMining: https://mathmining.xyz — RAW contains only
  `pdhqsv|327|2026-12-15|Colby J|SOLVED|EXPOSITION` for 327; `327` is not in
  `NOORIG`; no row for account `thealex9817` on 327.
- https://erdosproblemaday.com/problem/327 — status Open; one tracked
  attempt (Colby J, claimed SOLVED, our verdict SKIPPED, badge EXPOSITION).

See `logs/frontier_check.txt` for fetch hashes and details.

## Method (exact)

Write a forbidden pair as `x=g·a, y=g·b`, `gcd(a,b)=1`, `a<b`. Then
`(x+y)|2xy` iff `g·(a+b) | 2g²ab` iff `(a+b)|2g` (since
`gcd(a+b,ab)=1`), so `g = k·(a+b)/gcd(a+b,2)`. `code/graph.py` uses this
characterization; the verifier instead builds edges by direct pairwise
divisibility checks.

For each `n` the exact solver pipeline is:

1. **Sound reductions** (`code/reductions.py`): isolated vertices included;
   leaf included deleting its neighbour; adjacent degree-2 triangle vertex
   included deleting the triangle; non-adjacent degree-2 folding (3 vertices
   → one new vertex, `α(G)=α(G')+1`). Everything is logged for witness lifting.
2. **Exact residual MIS**: the reduced graph (about 300 vertices, 1300 edges
   at these sizes) is solved by the PACE 2019 `WeGotYouCovered`
   branch-and-reduce kernel (`code/third_party/PACE2019`, compiled by
   `code/build_bnr.sh` into `code/bin/bnr`; a minimal wrapper is
   `code/bnr_main.cpp`). The kernel is deterministic and single-threaded.
3. **Witness lifting and direct check**: the reduced independent set is lifted
   through the reduction log and every pair in the lifted set is checked
   against `(x+y) ∤ 2xy`.
4. **Exactness**: isolated `n` gives `a(n)=a(n-1)+1`; an increment term with
   a valid witness of size `a(n-1)+1` is exact because monotonicity gives
   `a(n) ≤ a(n-1)+1`; a plateau term (`a(n)=a(n-1)`) is certified by the
   exact solver returning optimum `a(n-1)` on the reduced residual graph.

## Files

```
README.md                         this file
body.txt                          MathMining body (sections ... claim=partial)
verify.py                         independent verification script
manifest.sha256                   sha256 of all package files (except itself)
code/graph.py                     exact edge generator / definition checks
code/reductions.py                sound reductions + witness reconstruction
code/solve_common.py              reduction-to-solver wrapper and checks
code/extend_A398582.py            reproducible extension driver
code/bnr_main.cpp                 minimal PACE-2019 exact-MIS wrapper
code/build_bnr.sh                 builds code/bin/bnr
code/bin/bnr                      compiled single-thread exact solver
code/test_reductions.py           reduction validation vs OEIS b-files (n≤60)
code/third_party/PACE2019/        minimal PACE-2019 exact-MIS source snapshot
results/A398582_extended_1201_1225.tsv   exact new terms + deltas/notes
results/witnesses_A398582_1201_1225.json  explicit witness set for every new n
results/extension_records.json    solver metadata for every new n
results/summary.json              machine-readable result summary
results/A398582_b-file_1200.txt   published A398582 b-file snapshot
results/A384927_b-file_5000.txt   published A384927 b-file snapshot
results/A398691_b-file_1200.txt   published A398691 b-file snapshot
logs/frontier_check.txt           live-source fetch hashes and frontier notes
logs/solver_build.txt             solver build command/output
logs/reduction_validation.txt     reduction validation output
logs/extension_run.txt            logged extension run
logs/verify_output.txt            independent verifier output
logs/commands.txt                 command summary
```

## Reproduce / verify

```bash
cd /home/alexis/Documentos/git/General/erdos/327
bash code/build_bnr.sh
nice -n 10 python3 code/test_reductions.py
nice -n 10 python3 verify.py
```

`verify.py` independently (without importing `code/`) builds the forbidden
edge graph for `n≤1225` by direct `(2*x*y) % (x+y) == 0` checks; verifies
all stored witness sets directly; checks deltas and isolated flags; and
reruns the exact solver on every plateau term and on the baseline `n=1200`.
`logs/verify_output.txt` records the run.

## Limitations

- Extension stops at `n=1225`; no value for `n≥1226` is claimed.
- No DRAT/LRAT or formal solver proof is exported: plateau upper bounds rely
  on the exact PACE-2019 branch-and-reduce code and the independent solver
  rerun. Witness lower bounds are directly checkable.
- A384927 and A398691 were not extended (A384927 frontier remains n=5000,
  A398691 remains n=1200).
- No asymptotic or structural claim about optimal sets is made.
- All runs used `nice -n 10`, a single solver thread, <1 GB RAM, files
  <100 MB, scratch under `/tmp/opencode/327`; no git add/commit/push.
