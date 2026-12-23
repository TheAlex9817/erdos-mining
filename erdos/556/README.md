Erdos problem 556 -- three-colour Ramsey numbers of cycles
============================================================

Statement (erdosproblems.com/556):

  Let R_3(G) be the least m such that every 3-colouring of the edges of
  K_m contains a monochromatic copy of G.  Conjecture (Bondy-Erdos):

      R_3(C_n) <= 4n - 3   for all n >= 4.

  The inequality is best possible for odd n: a 3-colouring of K_{4n-4}
  with no monochromatic C_n exists for odd n (see "Constructions"), so
  R_3(C_n) >= 4n-3 and the conjecture is R_3(C_n) = 4n-3 for odd n.

  Known: Luczak (1999) R_3(C_n) <= (4+o(1))n; Kohayakawa-Simonovits-
  Skokan R_3(C_n) = 4n-3 for all sufficiently large odd n; Benevides-
  Skokan R_3(C_n) = 2n for all sufficiently large even n.  Exact small
  values in the literature include R_3(C_3)=17, R_3(C_4)=11, R_3(C_5)=17,
  R_3(C_6)=12, R_3(C_7)=25, R_3(C_8)=16, R_3(C_10)=20; the first open
  case is R_3(C_9): 33 <= R_3(C_9) is known, and proving R_3(C_9) <= 33
  would settle it.

This directory is PARTIAL
--------------------------

Nothing here proves or disproves the conjecture.  It is a set of exact
finite computations with machine-checkable certificates:

  README.md          this file
  body.txt           self-contained submission text
  links.txt          sources and tools
  hashes.txt         SHA-256 of every committed file except hashes.txt
  code/              all programs
  certificates/      CNF/DRAT proofs, witnesses, Toeplitz data
  logs/              solver output, exhaustive scans, timed-out attempts
                     (logs/commands.log: exact command lines)

Code map
--------

  code/ramsey556.py        CNF encoding of "3-colouring of K_N with no
                           monochromatic C_n" (one variable per edge and
                           colour, one negative clause per n-cycle and
                           colour, "at least one colour" per edge), sound
                           symmetry-breaking clauses, and an independent
                           witness verifier (brute force over n-subsets
                           and cyclic orders).
  code/solve.py            runs CaDiCaL on the CNF, logs an ASCII DRAT
                           proof, checks it with drat-trim, decodes and
                           independently verifies SAT witnesses.
  code/toeplitz.c          exhaustive search over all Toeplitz
                           (translation-invariant) 3-colourings of K_N,
                           with a memoized exact C_n test per difference
                           set (bipartite shortcut for odd n, subset
                           monotonicity, node budget that reports
                           "undecided" instead of guessing).
  code/verify_toeplitz.py  independent Python re-derivation of the
                           Toeplitz conclusions for n=9 (separate
                           exhaustive DFS, monotonicity, combinatorial
                           count) and structural check of the K_32
                           witness.
  code/cyclecheck.c       second independent C_n verifier in C (DFS fixing
                           the smallest cycle vertex), different algorithm
                           from the Python verifier.
  code/pathcheck.c         exact longest simple path per colour class by
                           subset DP (N <= 24); a colour whose longest
                           path has fewer than n vertices contains no C_n.
  code/constructions.py    the odd-n construction (all n odd, 5..101)
                           and the Dzido-Nowik-Szuca even-n construction
                           (n = 6..12 checked by pathcheck).
  code/extremal.py         CNF for "C_n-free graph on N vertices with at
                           least k edges" (extremal-number certificates;
                           its sequential-counter cardinality encoding is
                           self-tested against brute force, see
                           logs/extremal/counter_selftest.log).
  code/run_degree_split.sh complete degree case split at vertex 0 for
                           one (N,n): every colouring is equivalent to one
                           of the cases r1>=r2>=r3, so UNSAT in every case
                           proves UNSAT overall.
  code/run_toeplitz.sh     the Toeplitz scans of the table below.

Verified results
----------------

(A) Exact values re-derived with certificates

  R_3(C_3) = 17:
    * N=16: explicit 3-colouring, SAT, verified by the independent
      Python verifier (certificates/c3_N16.witness.json).
    * N=17: UNSAT, CaDiCaL 0.1 s, DRAT proof checked by drat-trim
      (certificates/c3_N17.cnf, .drat, .drat-trim.log).  The CNF adds the
      sound symmetry-breaking constraints of ramsey556.symmetry_clauses
      ("sort": edge (0,1) is red and the colours of (0,1),...,(0,16) are
      non-decreasing); without them CaDiCaL did not finish in a 120 s
      logged attempt (logs/nosym/, reproducible) and had not finished
      after 933 s in an earlier run with a 2.6 GB partial proof.

  R_3(C_4) = 11:
    * N=10: explicit 3-colouring, SAT, verified (certificates/
      c4_N10.witness.json).
    * N=11: UNSAT by the complete degree case split over the 14
      partitions of 10, every case solved by CaDiCaL with a DRAT proof
      checked by drat-trim (certificates/deg11_4/, logs/deg/11_4/).
      Case r1,r2,r3 = (4,3,3) was the hard one: 1202 s of solving and an
      810 MB DRAT proof, checked by drat-trim in 1172 s; all other cases
      took 0.1-31 s.  Proofs of the cases are regenerable from the
      committed CNFs and recorded commands; their SHA-256 is in the
      result records (only the two smallest DRATs are committed).
    * Consequence: R_3(C_4) = 11.

(B) Toeplitz (translation-invariant / circulant) colourings

  T(n) = largest N in the scanned range such that some Toeplitz
  3-colouring of K_N avoids a monochromatic C_n.  Every Toeplitz
  colouring is a genuine colouring, so T(n) <= R_3(C_n)-1.  All scans are
  exhaustive over the 3^floor(N/2) colourings (logs/toeplitz/table.log).

    n    scanned N range   T(n)   R_3(C_n) (known/status)
    3      3..18            14      17
    4      4..13             7      11
    5      5..19            16      17
    6      6..15             8      12
    7      7..27            24      25
    8      8..18          none     16
    9      9..36            32      >=33, <=33 open
   10     10..22          none     20

  For n=9 (the first open case) the transition is sharp: 6 Toeplitz
  colourings avoid C_9 on K_32 (e.g. difference classes {4,8,12,16},
  {1,3,...,15}, {2,6,10,14}: four K_8 cliques, and two bipartite classes),
  and an exhaustive check of all 43,046,721 Toeplitz colourings of K_33
  finds none without a monochromatic C_9; no difference set was
  undecided.  The scan 9..36 also finds no Toeplitz witness above 32, so
  no circulant colouring certifies R_3(C_9) > 33 in that range.
  The n=9 conclusions were re-derived independently in Python
  (code/verify_toeplitz.py): the same 47 free difference sets (maximal
  ones of size <= 3), every 4-set contains a C_9, and the count of good
  colourings is 0.

(C) Lower-bound constructions (verified, not new bounds)

  Odd n: for every odd n in 5..101 the 4-part colouring below is checked
  to avoid C_n, so R_3(C_n) >= 4n-3 (logs/constructions):
    V = V0 u V1 u V2 u V3, |Vi| = n-1; colour 0 = inside the Vi (four
    disjoint K_{n-1}, no C_n since n-1 < n); colour 1 = Vi-Vj for j-i odd
    (bipartite); colour 2 = Vi-Vj for j-i even, i != j (bipartite).
    Both bipartite classes contain no odd cycle, in particular no C_n.
  Even n = 2m: the Dzido-Nowik-Szuca construction (EJC 2005 #N13) on
  2n-1 vertices, R_3(C_n) >= 2n, verified for n=6,8,10,12 by exact
  longest-path DP: every colour class has longest path n-2 vertices
  (pathcheck.c, exact for N <= 24).

(D) Encoding self-test

  For every 3 <= n <= N <= 5 the CNF and the exhaustive brute force
  agree on SAT/UNSAT (ramsey556.py selftest 5).  Every SAT model obtained
  in this package was decoded and checked by the independent Python
  verifier, and the three committed witnesses also by cyclecheck.c
  (different algorithm and language); a positive control confirms it
  reports a triangle when one exists.

Attempted, NOT decided (recorded honestly, no bound claimed)
-----------------------------------------------------------

  * R_3(C_5) at N=17: all 30 degree cases hit a 240 s timeout each
    (logs/deg/17_5/).  The lower bound R_3(C_5) >= 17 is the verified
    construction; R_3(C_5) = 17 is known in the literature (Yang and
    Rowlinson 1992) but not re-proved here.
  * R_3(C_6) at N=12: all 16 degree cases hit a 180 s timeout each
    (logs/deg/12_6/).
  * ex(11,C_4) <= 18 via SAT ("C_4-free graph on 11 vertices with 19
    edges" UNSAT): timeout at 900 s (logs/extremal/).  This would have
    given R_3(C_4) <= 11 by counting: 3*18 < 55.

Exact commands
--------------

  python3 code/ramsey556.py selftest 5
  python3 code/solve.py 16 3 logs/small               # SAT witness
  python3 code/solve.py 17 3 logs/small --sym sort    # UNSAT + DRAT
  bash code/run_degree_split.sh 11 4 300              # R_3(C_4) > 11
  bash code/run_toeplitz.sh                           # Toeplitz scans
  python3 code/verify_toeplitz.py                     # independent redo
  python3 code/constructions.py                       # constructions
  python3 code/extremal.py 11 4 19 logs/extremal --timeout 900

Limits
------

  * No proof of the general conjecture; no new exact values are claimed:
    the exact values are classical and this is independent verification.
  * Upper bounds are certified for the CNF at hand by DRAT proofs
    checked with drat-trim.  The CNF encoding is validated by the
    exhaustive self-test on N <= 5 and by independent verification of
    every SAT model, not formally.
  * Symmetry-broken UNSAT proofs certify the strengthened CNF; the
    symmetry argument (documented in code/ramsey556.py) is a mathematical
    step, not machine-checked.
  * Toeplitz results concern a restricted family of colourings; they give
    no statement about R_3(C_n) itself.
  * Constructions are lower bounds only; the longest-path certificate is
    exact only for N <= 24.
  * No Lean formalisation.
