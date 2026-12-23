# Erdős problem #617 — partial computational results

**Problem (exact statement).** Let r ≥ 3. If the edges of K_{r²+1} are
r-coloured, then there exist r+1 vertices with at least one colour missing on
the edges of the induced K_{r+1}. Equivalently: there is no *balanced*
r-colouring of K_{r²+1}, where balanced means that every (r+1)-subset of
vertices spans all r colours. Conjectured by Erdős and Gyárfás [ErGy99].

**Status: OPEN in general.** Erdős and Gyárfás proved r = 3 and r = 4, observed
that r = 2 is false, and showed the property fails for infinitely many r when
r²+1 is replaced by r².

**This directory does NOT prove the conjecture.** It contains independently
verified computational evidence: exact small cases with machine-checkable
UNSAT certificates, explicit extremal constructions, and a symmetry-restricted
statement for the open case r = 5.

## The equivalence used

A balanced colouring is an edge colouring such that for every colour c, the
graph G_c formed by the c-coloured edges has independence number ≤ r: a set
missing colour c is exactly an independent set of G_c. Hence

    balanced r-colouring of K_n  ⟺  α(G_c) ≤ r for every colour c.

(Consequently also ω(G_c) ≤ r, since a c-clique misses the other colours on
its vertices.) The CNF encodes "every (r+1)-set has a c-edge" for every c, and
the checker checks the definition directly; the two formulations are
cross-validated by brute force in `balance.py selftest`.

## Verified results

| case | statement | certificate |
|---|---|---|
| r=2, n=5 | balanced 2-colouring exists (largest is n=5) | `certs/k5_r2.col`, checker PASS |
| r=2, n=6 | no balanced 2-colouring | CaDiCaL UNSAT + DRAT verified (`certs/k6_r2.drat`) |
| r=3, n=9 | balanced 3-colouring exists (AG(2,3)) | `certs/ag3.col`, checker PASS |
| r=3, n=10 | **no balanced 3-colouring** | CaDiCaL UNSAT + DRAT verified by drat-trim (52.6 s) |
| r=4, n=16 | balanced 4-colouring exists (AG(2,4), GF(4)) | `certs/ag4.col`, checker PASS |
| r=4, n=17 | no Z_17-invariant balanced 4-colouring | circulant CNF UNSAT + DRAT verified |
| r=5, n=25 | balanced 5-colouring exists (AG(2,5)) | `certs/ag5.col`, checker PASS |
| r=5, n=26 | no Z_26-invariant balanced 5-colouring | circulant CNF UNSAT + DRAT verified |

The r=3, n=10 result is an independent machine-checked reproduction of the
Erdős–Gyárfás r=3 case; the r=4 case is the next open challenge. The full K_17
instance was attempted with a 900 s cap and stopped without a verdict
(`logs/k17_r4_sym.cadical.log`): inconclusive, not a result.

Symmetry breaking in the r=3 CNF: every K_4 of a balanced 3-colouring is a
proper 3-edge-colouring with opposite edges equal, so after relabelling colours
and vertices the K_4 on vertices 0..3 can be fixed. Control: with the same
units K_9 remains SAT and the model passes the checker (`certs/k9_r3_sym.col`).

## Explicit constructions (sharpness at n = r²)

For every prime power q, AG(2,q) has q+1 directions of lines. If K_{q²} is
coloured by assigning each direction one of q colours (any surjection), then
any q+1 points contain a pair in every direction: a set with no pair in
direction d meets every d-parallel line at most once, so has at most q points.
Hence K_{q²} admits a balanced q-colouring for every prime power q
(verified computationally here for q = 2, 3, 4, 5; q = 4 uses GF(4) =
F_2[w]/(w²+w+1)). This is the standard construction behind the known failure
at n = r², and it shows n = r²+1 is the right frontier.

## The open case r = 5

K_26 with 5 colours is not settled here. What is established:

- K_25 has a balanced 5-colouring (AG(2,5), verified).
- No balanced 5-colouring of K_26 is invariant under the cyclic group Z_26
  (circulant CNF, UNSAT, DRAT verified).
- Counting: in any balanced 5-colouring of K_26 each G_c satisfies
  α, ω ≤ 5. Since the complement is K_6-free on 26 vertices,
  e(G_c) ≥ C(26,2) − ex(26,K_6) = 325 − 270 = 55 (Turán); equality would force
  the complement to be T_5(26), whose complement is five cliques 6+5+5+5+5 and
  has ω = 6, contradiction. So e(G_c) ≥ 56 and 5·56 = 280 ≤ 325 (slack 45).
  A 2026 write-up at erdosproblemaday.com claims the exact minimum is 59; that
  stronger bound is NOT independently verified here.

## Limits

- No proof or disproof of the conjecture for any r ≥ 5.
- The Z_26-invariance statement is a strict sub-family: it does not rule out
  non-circulant balanced colourings of K_26.
- The r=4 K_17 SAT attempt is time-capped; inconclusive if it times out.
- No Lean formalisation is included; the certificates are DIMACS CNF, DRAT,
  colouring files, and drat-trim/CaDiCaL logs.

## Tooling

- CaDiCaL (commit 601d873c26b9061c6f35a5a39d59a18ed175010e), proof `--binary=false`.
- drat-trim (commit 2e3b2dc0ecf938addbd779d42877b6ed69d9a985) as the
  independent proof checker.
- Python 3.15.2 (`code/balance.py`, `code/circulant.py`); no other dependencies.

Exact commands, versions, hashes and logs are in `logs/`, `certs/SHA256SUMS`,
and `code/run_all.sh`.

## Submission

Submitted once to erdosproblemaday.com on 2026-12-23T15:05:34Z as a PARTIAL
result (problem 617). The server answered HTTP 400 with the notice
"That's five in an hour from one place — give it a rest and try again later."
(an hourly intake cap), so no slug was assigned. The response body is saved as
`response.html`; details in `logs/submission-2026-12-23.log`.

