Erdos problem 167 -- Tuza's triangle packing/covering conjecture
================================================================

Statement (erdosproblems.com/167; Formal Conjectures ErdosProblems/167.lean):

  For every finite simple graph G,
      tau(G) <= 2 nu(G),
  where nu(G) is the maximum number of pairwise edge-disjoint triangles of G
  and tau(G) is the minimum number of edges meeting every triangle of G.
  Equivalently: if G has at most k edge-disjoint triangles, at most 2k edges
  can be removed to make G triangle-free.  Conjectured by Zs. Tuza.

This directory is PARTIAL
-------------------------

It contains an exhaustive, certificate-carrying verification of Tuza's
inequality for every simple graph on at most 11 vertices, the exact census
of all graphs attaining equality tau = 2 nu through 11 vertices, and an
exact (nu, tau) census through 10 vertices.  It is NOT a proof of Tuza's
conjecture and does not decide the Erdős problem.

Contents
--------

  README.md          this file
  body.txt           self-contained submission text
  links.txt          sources and tools
  hashes.txt         SHA-256 of every file except hashes.txt itself
  code/              all programs (see "Code map")
  certificates/      census outputs, extremal lists, certificates
  logs/              build and run records, cross-check records

Code map
--------

  code/tuza_sweep.cpp       C++17 exhaustive census driver.
                           - graph6 reader for n <= 11 (64-bit edge masks;
                             graph6 bit order is nauty's column-major upper
                             triangle, checked against showg).
                           - sweep mode: for every graph builds a triangle
                             packing P and an edge cover C with |C| <= 2|P|
                             (several deterministic greedy orders for P, a
                             greedy cover for C; exact branch-and-bound
                             fallback).  |C| <= 2|P| proves tau <= 2 nu
                             directly from the definitions.
                           - exact mode: exact nu and tau by branch-and-bound
                             (packing: include/exclude with a greedy-cover
                             upper bound; cover: branch on an uncovered
                             triangle's edges with a packing lower bound).
                           - multi-threaded; all aggregates are order
                             independent and certificates are sorted by
                             stream position, so output does not depend on
                             the thread count (checked: identical output
                             with 1, 4, 16 threads at n = 7).
  code/verify_167.py       Independent Python verifier: different graph6
                           parser (bit strings), triangles by vertex-triple
                           scan, memoized definition-level recursions for nu
                           and tau, certificate checker, brute-force
                           controls, nauty showg cross-check.
  code/select_candidates.py  From a sweep certificate file, extracts exactly
                           the graphs that can attain tau = 2 nu (|C| = 2|P|;
                           see "Completeness of the extremal list").
  code/analyze_extremal.py  Structure of graphs with tau = 2 nu: components,
                           K4-freeness, decomposition into edge-disjoint
                           K4/K5 blocks plus triangle-free remainder.
  code/run_all.sh          Reproduces the census.
  code/make_hashes.sh      Regenerates hashes.txt.

Results
-------

Census over all graphs on n vertices (not only connected ones), from a
single graph6 stream per order.  "graphs" agrees with OEIS A000088.

  n       graphs   tri-free   certified   |C|=2|P|   exact tau=2nu
  1            1         1           1         0          0
  2            2         2           2         0          0
  3            4         3           4         0          0
  4           11         7          11         1          1
  5           34        14          34         3          3
  6          156        38         156         9          9
  7         1044       107        1044        31         31
  8        12346       410       12346       143        142
  9       274668      1897      274668       792        766
 10     12005168     12172    12005168      6175       5756
 11   1018997864    105071  1018997864     66292      58901

  * Column 3: triangle-free graphs.
  * Column 4: graphs for which a packing P and a cover C with |C| <= 2|P|
    were constructed (all of them).  At n = 11 exactly one graph needed the
    exact branch-and-bound fallback; no counterexample was found.
  * Column 5: graphs whose recorded certificate is tight, |C| = 2|P|.
  * Column 6: graphs with tau = 2 nu exactly (at n = 11: among the
    candidates of column 5, see below).

Exact census for n <= 10 (full (nu,tau) distributions in certificates/):

  n     graphs   max nu   max tau   max(tau-2nu)   min(tau-2nu)
  5         34        2         4             0             -2
  6        156        4         6             0             -4
  7       1044        7         9             0             -6
  8      12346        8        12             0             -8
  9     274668       12        16             0            -10
 10   12005168       13        20             0            -12

  At n = 11 the 66,292 candidates have max nu 12, max tau 13,
  max(tau-2nu) = 0 and min(tau-2nu) = -11.

Graphs with tau = 2 nu (nu > 0), complete list up to isomorphism:

  n     all   connected
  4       1           1
  5       3           2
  6       9           5
  7      31          19
  8     142          99
  9     766         583
 10    5756        4805
 11   58901       52203

  Total 65,609 (1 MB list in certificates/extremal_n1_11.txt).  The
  connected counts for n = 4..9, 1,2,5,19,99,583, reproduce exactly the
  independent audit published by erdosproblemaday.com (working report 167),
  which is an external check of this pipeline.

  Structure (code/analyze_extremal.py, exact backtracking): every one of the
  65,609 extremal graphs is an edge-disjoint union of K4/K5 blocks plus edges
  that lie in no triangle; none is K4-free.  Observed on the finite list
  only, not a theorem here.

Completeness of the extremal list
---------------------------------

For any graph with p = |P| <= nu and tau <= c = |C|: if tau = 2 nu then
c >= 2p, while the sweep certifies c <= 2p.  Hence tau = 2 nu forces
c = 2p, so exact treatment of every graph whose sweep certificate is tight
decides the complete extremal set.  That is certificate column 5, and at
n = 11 gives 58,901 extremal graphs.  The same argument shows the exact
n = 11 values are needed only on those candidates.

Method
------

* Enumeration: nauty geng (graph6), one graph per isomorphism class, all
  graphs.  (No additivity-over-components reduction is used anywhere.)
* Certificate: a triangle packing P and an edge set C meeting every
  triangle, with |C| <= 2|P|.  No optimality of P or C is claimed.
* Exact values: branch-and-bound as described in the code header, pruned by
  valid bounds only (a packing is a lower bound; a cover and |edges|/3 are
  upper bounds for nu; a packing is a lower bound for tau).
* Determinism: FNV-1a-64 fingerprints of the graph6 stream (offset basis
  1469598103934665603, prime 1099511628211, over the graph6 bytes without
  newline) let the two programs confirm they consumed the same stream.

Independent verification
------------------------

  * verify_167.py is a separate implementation (different parser, different
    triangle enumeration, different exact algorithms) and reproduces the
    exact census for ALL graphs with n <= 9, plus exact values on uniform
    samples at n = 10 (1,200 graphs) and n = 11 (1,018 graphs).
  * Every recorded certificate (67,310 at n <= 11) is re-checked from the
    graph definition by the Python checker.
  * All 65,609 graphs listed as extremal are re-solved exactly by the Python
    solver and confirmed to have tau = 2 nu.
  * The graph6 parser is checked against nauty's own showg decoder on every
    graph of order 6 and 7.
  * Brute force over all triangle/edge subsets agrees with the memoized
    solver for every graph with n <= 5; K4, K5 and the Mantel values
    tau(K_n) = C(n,2) - floor(n^2/4) are reproduced.
  * clang++ ASan/UBSan builds run clean on complete censuses at n <= 8
    (exact) and n <= 9 (sweep).

Limits
------

* Finite: all graphs with at most 11 vertices; exact census up to 10
  (11 only on the equality candidates, which is where it matters).
* No counterexample search beyond 11 vertices; no SAT encoding was needed.
* The Python audit covers every graph only for n <= 9 (it is ~10^3 times
  slower than the C++ sweep); orders 10 and 11 are covered by samples and
  by the complete candidate sets.
* Nothing here bears on the general conjecture.
