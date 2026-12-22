# (10,5) audit certificate: per-box pruning reasons + independent verifier

## What this is

`../window_close` closes the 128 lens cases that the exact `(10,5)` sweep
left undecided, using a new `two_class_clique` prune.  The reviewer of that
delivery re-ran it and got the same numbers, but could not check *why* each
box was closed.  This directory makes that checkable:

- `lensc_audit.c` -- `../window_close/lensc3.c` instrumented so that every
  visited box is written with its exact bounds and the reason that closed
  it.  The search, the arithmetic and every prune are unchanged.
- `cert_128.txt` -- the certificate for the 128 undecided cases
  (411 648 boxes, 411 905 lines, 59 100 508 bytes).
- `verify_cert.py` -- an independent verifier in exact integer arithmetic:
  it replays the tree from the cases and re-checks the mathematical
  argument of every reason, box by box.
- `corrupt_cert.py` -- adversarial tests: corrupted copies must be rejected.

## The chain for (10,5), and what is audited here

1. Reduction of Erdos #132 to lens cases [PROVED in `../structural_fix`].
2. `../window`: exact sweep of all 111 949 gauge orbits [EXACT]; with the
   Hopf-Pannwitz prune 111 821 cases are decided and 128 are left undecided
   (61 capped, 67 with survivor boxes), see `../window_close/README.md`.
3. This directory: the 128 undecided cases, box by box [EXACT].

Audited here, box by box: the whole search tree of all 128 cases,
411 648 boxes, 205 888 leaves, every leaf closed by a reason whose argument
the verifier re-checks exactly; no survivor, no cap.

**Not audited here:**

- the reduction (step 1), the values `g(1..6)` and Hopf-Pannwitz: cited
  inputs, see `../window/README.md`;
- the two-distance lemma itself: `../window_close/twodist.py` proves it
  exactly (all 32 768 colourings for n = 6, 0 feasible); this audit checks
  that the clique test is applied correctly when the lemma applies, not the
  lemma;
- the 111 821 cases decided in step 2: their certificate is the one of
  `../window`.  The full 111 949-case sweep is only summarized here
  (section "Full sweep"), because 287 million boxes is too many for a
  box-level Python audit;
- the C engine's arithmetic: the verifier recomputes every interval from
  the box in Python big integers, so the C code is the untrusted part.

## Certificate schema (v1)

Text, one record per line.  Fixed point `D = 2^60`; every number is 16 hex
digits and denotes a value in `[0, D]`.

    #CERT v1 nc=<classes> n=<lens points> target=<t0,...> cap=<cap> eps=<eps_bits> forbid=<0|1> extra=<class or -1>
    CASE <ci> <i0> <j0> <s0> ... <i(n-1)> <j(n-1)> <s(n-1)>
    N <lo0> <hi0> ... <lo(nc-1)> <hi(nc-1)> <REASON>
    END <ci> nodes=<n> surv=<s> capped=<c>

- `CASE`: item P has `|PA|^2 = u_i`, `|PB|^2 = u_j` and sign of y `s`; the
  items are exactly one line of the cases file.
- `N`: one visited box, in depth-first pop order (lower half first).  `U_t`
  is `[lo_t/D, hi_t/D]`.  A `SPLIT` box is split at the midpoint of its
  widest coordinate (first one on ties) into `[lo, mid]` and `[mid, hi]`,
  written lower half first.  Any other `REASON` closes the box.
- `END`: the engine's counters for that case.

A certificate is accepted iff every `N` box is exactly the next box of the
deterministic tree, every leaf reason is valid, every case ends with
`surv=0 capped=0`, and no box is left open.

## Reason codes

| code | engine test | argument (re-checked by the verifier) |
|---|---|---|
| `LENS` | `h2.hi < 0` for some item | `P=(x,s h)`, `x=(u_i-u_j+1)/2`, `h^2=u_i-x^2`: if `u_i < x^2` for all `u_i` in the box, no real P has `|PA|^2=u_i`, `|PB|^2=u_j`. |
| `COUNT` | `cnt[t] < 0` | class t has `target[t]` pairs; each item with `i=t` (resp. `j=t`) uses an A/P (B/P) pair of class t, so more than the target is impossible. |
| `CSUM` | `sum cnt != C(n,2)` | the remaining n(n-1)/2 lens-lens pairs must exactly fill the remaining class budgets. |
| `RANGE` | `U_t.hi <= 0 or U_t.lo >= D` | class values are squared distances of lens points: 0 < u_t < 1 (P differs from A,B and is strictly inside the diameter). |
| `UNIT` | `forbid_unit and U_t.lo >= D` | the only diameter pair is AB (the rare class).  Subsumed by `RANGE`; never emitted by this engine. |
| `HP` | Hopf-Pannwitz consequences | for a possible largest class t*: a>=2, b>=2, a+b>=3, c <= n-2 (the engine checks `cnt[t] <= n`).  HP is a cited theorem, see `../window/README.md` 2.2. |
| `DZERO` | `d2.hi <= 0` for a lens-lens pair | the 10 points are distinct; distance 0 would make two lens points equal. |
| `DUNIT` | `forbid_unit and d2.lo >= D` | a lens-lens pair at distance >= 1 would be a second diameter pair. |
| `POSS` | no class overlaps `d2` for some pair | every pair's true squared distance is one of the class values. |
| `MATCH` | class-capacity b-matching fails | assigning each lens-lens pair its true class uses class t exactly `cnt[t]` times; if no such assignment exists there is no configuration. |
| `CLIQUE2` | 6 points whose pairwise `poss` sets lie in one fixed pair `{t1,t2}` | 6 distinct planar points have at least 3 distinct distances (two-distance lemma, `../window_close/twodist.py`). |
| `COMMON` | in the class-q graph, an edge with > 2 common neighbours | an edge is a pair at distance `sqrt(u_q)`; a common neighbour lies on both circles, which meet in at most 2 points. |
| `K4` | the class-q graph contains a K4 | four pairwise equidistant points are impossible in the plane (at most 3). |
| `TRI` | `min|ab| > max|ac| + max|bc|` | triangle inequality. |

Structural markers: `SPLIT` (internal node), `SURV` (survivor: width
`<= 2^-40` or degenerate split; none in the delivered certificate), `CAP`
(node cap; none).

## Commands and key outputs

Everything below is reproducible with `sh run_audit.sh` (fast, no network,
no /tmp).  Individually:

    gcc -O2 -fopenmp -o lensc_audit lensc_audit.c
    ./lensc_audit search ../window_close/cases_undecided.txt \
        4 11 11 11 11 200000 40 1 -1 1 0 cert_128.txt reasons_128.txt
    python3 verify_cert.py ../window_close/cases_undecided.txt cert_128.txt

Engine (single thread, so the transcript is deterministic):

    SUMMARY cases=128 nodes=411648 capped=0 survivor_cases=0 threads=1
            cap=200000 eps_bits=40 elapsed=3.3s
    REASONS LENS=23734 HP=23820 DUNIT=16917 POSS=99399 MATCH=30876
            CLIQUE2=7374 COMMON=534 K4=3234 SPLIT=205760

Verifier (one core, exact integers):

    ACCEPT: 128 cases, 411648 boxes, every leaf closed by a valid argument
    reason counts: CLIQUE2=7374 COMMON=534 DUNIT=16917 HP=23820 K4=3234
                   LENS=23734 MATCH=30876 POSS=99399
    elapsed 52.3s

Sizes: `cert_128.txt` 59 100 508 bytes (59 MB), `reasons_128.txt` 12 086
bytes.  The certificate is deterministic:
`sha256(cert_128.txt) = 2876c295040982fd4704dce99d125a92e507a403554fe733fe8e56cea884d2b4`.

## Adversarial tests

    python3 corrupt_cert.py cert_128.txt corrupted
    python3 verify_cert.py ../window_close/cases_undecided.txt corrupted/bad_reason.txt
    python3 verify_cert.py ../window_close/cases_undecided.txt corrupted/bad_box.txt
    python3 verify_cert.py ../window_close/cases_undecided.txt corrupted/bad_drop.txt

All three are rejected:

    REJECT: case 0: reason COUNT does not hold on box [...]
    REJECT: case 0: box [...] != expected [...]
    REJECT: case 0: box [...] != expected [...]

`bad_reason` replaces a leaf's reason (in a case that passed the root prune,
so `COUNT` cannot hold: the `cnt` budgets do not depend on the box);
`bad_box` moves one bound by one unit `2^-60`; `bad_drop` deletes a leaf
record (incomplete tree).

## Full sweep (summary only, not box-audited)

    ./lensc_audit search ../window/orbits_k5.txt 4 11 11 11 11 200000 40 1 -1 16 0 - reasons_full.txt
    SUMMARY cases=111949 nodes=287173045 capped=0 survivor_cases=0 threads=16 cap=200000 eps_bits=40 elapsed=257.2s
    REASONS LENS=31138578 HP=12714353 DUNIT=13406835 POSS=65511641
            MATCH=17171562 CLIQUE2=268889 COMMON=171887 K4=3258752
            SPLIT=143530548

This reproduces `../window_close`'s full-sweep numbers exactly.  Only the
128 cases get a box-level certificate: for 287 million boxes the transcript
would be tens of GB and the Python verifier would take days.

## Controls

    k=3 cases (../window/cases_k3.txt, 23 cases):   ACCEPT,   2 249 boxes
    k=4 cases (../window/cases_k4.txt, 3372 cases): ACCEPT, 1 686 510 boxes, 115.8s

Different case families produce completely different trees and are still
accepted, so the verifier is not tailored to one transcript.

## Trust base

The verifier is the trusted part now: 467 lines of Python, exact integers,
no floating point, no tolerance.  It shares with the engine the mathematical
specification (the lens reduction of `../window/README.md` and
`../structural_even`), not the code.  A bug in the specification itself
would not be caught by either; a bug in the C implementation (rounding,
overflow, a wrong prune) changes a box or a reason and is rejected.
