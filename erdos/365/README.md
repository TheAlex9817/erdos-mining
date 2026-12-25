# Erdős problem #365 — certified Pell-family consecutive powerful pairs beyond the published b-files

**Status: PARTIAL finite/structured computation.** This package does **not** settle
Erdős #365. It certifies 43 explicit pairs `(n, n+1)` of consecutive powerful
numbers beyond the endpoints of the published OEIS b-files for A060355 and
A060859, using exact Pell recurrences and direct integer certificates.

## Problem and checked frontier

Live sources checked on 2026-12-25 (raw files fetched to `/tmp/opencode/365/live`;
URLs, sizes, SHA-256 hashes and parse results in `results/live_sources.json`):

- **erdosproblems.com/365** (last edited 20 December 2026). The page asks:
  (1) whether all pairs of consecutive powerful numbers come from Pell equations,
  equivalently whether one endpoint must be a square — answer **no** (Golomb's
  `12167, 12168`; Walker's `7^3 x^2 = 3^3 y^2 + 1` family gives infinitely many
  counterexamples); and (2) whether the count of such `n <= x` is
  `(\log x)^{O(1)}` — **open**. OEIS links: `A060355`, `A060859`, `A175155`.
- **erdosproblemaday.com/problem/365** labels it OPEN (database updated 2025-09-20).
  Its working report `/report/365` (dated 2026-07-28) is PARTIAL: it reports an
  exhaustive certification `S(10^16)=26` (five pairs with neither endpoint a
  square) and quotes the located unconditional bound `S(x) << x^{29/100+eps}`.
  The page also lists an attempt by Aryan Hussain Sahir (2026-12-04, claimed PARTIAL).
- **mathmining.xyz** (embedded `const RAW`: 1712 rows; `const NOORIG`: 160 keys):
  one row for problem 365 — slug `2hw4be`, player `Aryan Hussain Sahir`,
  claimed `PARTIAL`, verdict `EXPOSITION`, not in NOORIG. Under the site's gem
  logic (`verdict == EXPOSITION` gives `car`, not `rub`), this is not a counted
  ruby; and `thealex9817` has 91 rows globally and **0** rows for problem 365.
  Problem 365 is not in NOORIG, and there is no `thealex9817` ruby for 365.
- **OEIS**: `A060355` b-file has 39 terms, last
  `3887785221910670811499` (22 digits; described as terms `< 10^22`);
  `A060859` (powerful `k^2-1`) b-file has 55 terms, last
  `173458377987059327318194778265794400` (36 digits; described as terms below
  `10^36`); `A175155` b-file has 292 numeric terms (not proved complete; its
  search used `y < 100000`). OEIS searches for two of the new terms returned
  `null` (no result).
- **Prime Puzzles problem 53** (linked from A060355): Wroblewski gives a
  `(3,7)` Pell family with published values `c[0..4]`; its largest displayed
  pair is `n = 27*d[4]^2`, a 129-digit non-square pair. Vantieghem's 95-digit
  pair was re-checked from the printed factorizations in `results/live_sources.json`.
  Wroblewski also reports an exhaustive non-square search to `500^6 = 1.5625e16`
  with 5 pairs, matching the epday report count.

## Canonical representation and recurrence

Every positive powerful integer has a unique representation `n = a^2 b^3` with
`b` squarefree. A consecutive powerful pair is therefore exactly a solution of

```
n = a^2 b^3,  n+1 = c^2 d^3,  b,d squarefree,
```

equivalently with `X = c d`, `Y = a b`:

```
d X^2 - b Y^2 = 1,   d | X,   b | Y.
```

For each non-`d=1` family `(b,d)` appearing among the 39 A060355 terms, we take
the smallest published seed `(X0,Y0) = (cd,ab)` and advance it by the fundamental
unit `A + B sqrt(bd)` of `Q(sqrt(bd))`:

```
X' = A X + B b Y,    Y' = B d X + A Y,
```

keeping only steps with `d | X` and `b | Y`. For each `d=1` family `b` appearing
in A060859, we power the fundamental unit of `Q(sqrt(b))` and keep powers with
`b | Y`. The code discovers all fundamental units from exact continued fractions.
Every emitted row is then certified directly by `a^2 b^3 + 1 = c^2 d^3` with
`b,d` squarefree; the certificate itself proves both endpoints powerful.

The 7 non-`d=1` families from A060355 are
`(1,5), (3,7), (7,2), (19,35), (23,2), (79,23), (1022,57)`;
the 13 `d=1` families from A060859 are
`2, 3, 5, 6, 7, 10, 11, 14, 15, 21, 46, 430, 1817`.

## Result

`results/new_terms.tsv` contains **43** certified rows. All 43 are absent from
the A060355 and A060859 b-files and all exceed the A060355 last term. Breakdown:

- 14 pairs with **neither endpoint square** (12 exceed the A060859 last term);
- 26 pairs with **`n+1` square** (all exceed the A060859 last term, consistent
  with that b-file being complete below `10^36`);
- 3 pairs with **`n` square**; their square roots appear in the A175155 b-file,
  so those three are implicit there rather than new data;
- 1 row — `(3,7)` orbit step 7 — matches Wroblewski's published `c[1]` on the
  Prime Puzzles page. The code separately reproduces all four Wroblewski terms
  `c[1..4]`, including the 129-digit largest displayed pair;
- 20 rows exceed the 129-digit largest explicit pair found on the checked
  Prime Puzzles page, and none of those 20 appears on that page;
- 6 of the 14 neither-square pairs exceed that 129-digit pair.

Selected certified terms (full 43 rows and exact certificates in
`results/new_terms.tsv`):

| Property | Family / step | digits | `n` | `a` | `b` | `c` | `d` |
|---|---|---:|---|---:|---:|---:|---:|
| smallest neither-square beyond A060355 b-file | `(23,2)` step 2 | 23 | `68272646647195749782087` | 2368817569 | 23 | 92380088931 | 2 |
| smallest right-square beyond A060859 b-file | `(2,1)` Pell power 24 | 37 | `1394459165294282090654298769462387200` | 417501372047787720 | 2 | 1180872205318713601 | 1 |
| smallest neither-square beyond checked PrimePuzzles max | `(7,2)` step 42 | 134 | `59154640946468708158801820076378820720833104681280992988333981022457954308293482803226842499838238586360020642277474566723142965690567` | 415286058094915734447184278603493097921591621502753328651458740713 | 7 | 2719251757066378824600649391286205356910535238072697490799797520389 | 2 |
| smallest overall term beyond checked PrimePuzzles max | `(2,1)` Pell power 84 | 129 | `102463758474455465931490664257583475133394709354711009227461705329167731194951307702855716386486568009255320422349098480128643200` | 3578822405387969686957100146214204796279034658098867281517177020 | 2 | 10122438366048739045860854232589359916350238648910515500799041601 | 1 |

The headline claims are exact finite identities:

```
2368817569^2 * 23^3 = 68272646647195749782087
92380088931^2 * 2^3  = 68272646647195749782088

417501372047787720^2 * 2^3 = 1394459165294282090654298769462387200
1180872205318713601^2      = 1394459165294282090654298769462387201
```

These are structured terms from classical Pell families, **not** a new proof of
infiniteness (which is classical: Mahler, Walker/Wroblewski) and **not** claimed
to be the next terms of any sequence or the smallest unrecorded pairs.

## Independent verification and files

- `independent_verification/verify_new_terms.py` (stdlib only, does not import
  the generator) re-checks every new certificate, every published canonical
  row, all flag/comparison assertions, the copied b-file hashes, the live-source
  assertions and the Wroblewski reproduction. Log: `logs/independent_verify.log`
  (`checks=1475 failures=0`, `status=PASS`).
- `code/check_live_sources.py` parses the saved live sources and writes
  `results/live_sources.json`; log: `logs/live_checks.log`.
- `code/pell_extension.py` does the factorization, recurrence generation and
  certificate checks; writes `results/a060355_canonical.tsv`,
  `results/a060859_families.tsv`, `results/new_terms.tsv`,
  `results/summary.json`; log: `logs/compute.log` (main run: 0.40 s wall,
  16,232 KB max RSS, `nice -n 10`, single-thread env).
- `results/oeis_A060355_b.txt`, `results/oeis_A060859_b.txt`,
  `results/oeis_A175155_b.txt` are byte copies of the live b-files; their
  SHA-256 hashes are in `results/live_sources.json`.
- Largest package file is the A175155 b-file, 148,835 bytes; all files are far
  below 100 MB.
- `logs/commands.txt` records fetch, parse, compute, verification and manifest
  commands with observed outputs. `manifest.sha256` covers every file except
  itself.

Reproduce locally (from the package root):

```sh
cd /home/alexis/Documentos/git/General/erdos/365
# live files from logs/commands.txt must be in /tmp/opencode/365/live
nice -n 10 python3 code/check_live_sources.py > logs/live_checks.log 2> logs/live_checks.err
nice -n 10 env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
  python3 code/pell_extension.py > logs/compute.log 2> logs/compute.time
nice -n 10 env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
  python3 independent_verification/verify_new_terms.py > logs/independent_verify.log 2> logs/independent_verify.time
```

## What is NOT claimed

- No proof of the open `(\log x)^{O(1)}` counting question; no resolution of
  Erdős #365.
- No exhaustive enumeration above the published range, and no claim that the
  listed terms are the next terms of A060355/A060859 or that no smaller
  unrecorded pairs exist.
- No claim of global novelty for the infinite Pell families (Mahler,
  Walker/Wroblewski and the other small-kernel families are classical); the
  contribution is exact certified explicit terms and a reproducible certificate
  table beyond the checked b-file endpoints, with all checked-source caveats.
- No verification of OpenAI's 2026 preprint or any other claimed proof in the
  #364/#365 orbit, and no Lean formalization.
- No MathMining submission, no OEIS edit, no git commit/push.

AI disclosure: code, computation, certificates and reports were produced by AI
agents in OpenCode; the human operator directed the project and approved this
package.
