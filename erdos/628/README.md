Erdos problem 628 -- Erdos-Lovasz Tihany conjecture
====================================================

PARTIAL computational evidence.  This directory contains exhaustive finite
checks with certificates and an independent verifier.  It does NOT prove
the conjecture.

Statement (erdosproblems.com/628, [1] in links.txt):

  Let G be a graph with chromatic number k containing no K_k.  If a,b >= 2
  and a+b = k+1, must there exist two disjoint subgraphs of G with chromatic
  numbers >= a and >= b respectively?

Convention: chi(G) is the chromatic number, omega(G) the clique number.  G is
(a,b)-splittable if V(G) = S u (V\S) with chi(G[S]) >= a and chi(G[V\S]) >= b.
"Two disjoint subgraphs" is equivalent to this partition form: disjoint
subgraphs give S and V\S (leftover vertices may be added to either side, and
adding vertices never lowers the chromatic number), and a partition gives
the two induced subgraphs.

What is verified here
---------------------

 (1) Direct exhaustive check of the conjecture for EVERY graph on
     2..11 vertices: 1,031,291,297 graphs, of which 102,913,962 satisfy
     omega < chi; 144,408,510 (graph, pair) checks; every one had a
     witness split.  No counterexample.

 (2) Double-critical census (the s=2 reduction, see below): the only
     connected double-critical graphs found are the complete graphs
     K_2,...,K_12.  Unpruned through 10 vertices, unpruned at 11 vertices,
     and at 12 vertices with the min-degree pruning justified by [9].

 (3) Independent verification: a separate Python implementation with a
     different exact chromatic-number algorithm, self-tested against a
     third brute-force method, agrees with the C scanner on every graph
     with n <= 9 and re-verifies every committed certificate.

Known cases and context (not re-proved here)
--------------------------------------------

The pairs (a,b) in {(2,2),(2,3),(2,4),(3,3),(3,4),(3,5)} are settled in the
literature [5,6,7].  For the s=2 case, a minimal counterexample is
double-critical [7, Sect. 4]: connected k-chromatic with chi(G-x-y)=k-2 for
every edge xy.  So the (2,t) case of the conjecture is the double-critical
graph conjecture ("G double-critical => G = K_k"), which is known for k <= 5
[6] and open for k >= 6.  For a non-complete double-critical k-chromatic
graph, [9] gives delta(G) >= k+1 and no K_{k-1}.  This directory does not
claim novelty over prior PARTIAL work [11,12]; it is an independent
reproduction with its own certificates.

Directory layout
----------------

  README.md          this file
  body.txt           self-contained evidence text (statement, method, results, limits)
  links.txt          sources, tools, prior work
  hashes.txt         SHA-256 of every committed file except hashes.txt itself
  code/              C scanner, Python verifier, runner scripts, helper scripts
  certificates/      witness streams (full or sampled), double-critical lists
  logs/              exact commands, aggregate summaries, stream hashes, controls

Code map
--------

  code/elt628.c          C scanner.  ELT mode: exact chi by DSATUR-style
                         backtracking with a clique bound, omega by branch
                         and bound, then all subsets via a memoised
                         chromatic DP to find a witness.  DC mode:
                         double-critical test over every edge.
  code/verify_elt628.py  independent verifier.  Exact chi by subset DP over
                         independent sets (a different algorithm), validated
                         against brute-force set partitions on all graphs
                         n <= 6.  Modes: --self-test, --cross-check N,
                         --verify-cert, --verify-dc, --verify-dc-complete,
                         --summary-check.
  code/merge_summary.py  merge per-residue aggregate summaries.
  code/run_elt_n11.sh    exhaustive ELT scan of all 11-vertex graphs, 16 parts.
  code/run_dc_n11_full.sh unpruned double-critical census at 11 vertices.
  code/make_hashes.sh    regenerate hashes.txt.

Reproduce (see logs/commands.txt for the exact full list)
---------------------------------------------------------

  cd erdos/628
  gcc -O2 -march=native -o code/elt628 code/elt628.c
  geng -q 10 | code/elt628 --mode elt --summary logs/elt_n10.summary
  code/run_elt_n11.sh
  code/run_dc_n11_full.sh
  geng -q -d7 12 | code/elt628 --mode dc
  python3 code/verify_elt628.py --self-test
  python3 code/verify_elt628.py --cross-check 8

Limits
------

  - Finite checks only: no proof of the conjecture, and no claim about any
    infinite family beyond what is listed.
  - Direct exhaustive check: all graphs up to 11 vertices.
  - Census at 12 vertices is pruned to delta >= 7; it is complete for
    NON-COMPLETE double-critical graphs with k >= 6 only because of the
    published bound delta >= k+1 [9] and the settled k <= 5 case [6].
  - Certificate streams for n = 10 and 11 are sampled (every 1000th graph
    at n = 10; every 10000th line of each residue-class stream at n = 11);
    the SHA-256 of the complete streams is recorded in logs/.
  - The C scanner was cross-checked against the independent verifier on all
    graphs with n <= 9; samples beyond that.
