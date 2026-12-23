Erdos problem 551 -- cycle-complete graph Ramsey numbers
========================================================

Statement (erdosproblems.com/551):

  Prove that R(C_k, K_n) = (k-1)(n-1) + 1 for k >= n >= 3,
  except when n = k = 3.

Convention: R(G,H) is the least N such that every graph on N vertices
contains G as a subgraph or has an independent set of size |V(H)| (a copy of
H in the complement).  Hence R(C_k,K_n) > N iff some graph on N vertices has
no k-cycle and independence number < n.

Prior work (from the problem page): Bondy--Erdos proved the identity for
k > n^2 - 2; Nikiforov for k >= 4n + 2; Keevash--Long--Skokan for
k >= C log n / log log n.  The page also records a 2026 claimed proof
(OpenAI, github.com/openai/math), now refereed by erdosproblemaday.com.
Nothing below is a solution of the conjecture: it is a set of exact finite
cases, each with a machine-checkable certificate.

This directory is PARTIAL
--------------------------

  README.md          this file
  body.txt           self-contained submission text
  links.txt          sources and tools
  hashes.txt         SHA-256 of every file except hashes.txt itself
  code/              all programs (see "Code map")
  certificates/      witness records, standard constructions, SAT artifacts
  logs/              exact commands, solver output, exhaustive scan output

Code map
--------

  code/ramsey.py           pure-Python CNF encoding of
                           "exists graph on N with no C_k and alpha < n",
                           plus an independent graph verifier
                           (DFS for C_k, exhaustive subsets for alpha)
                           and an exhaustive CNF-vs-verifier self-test on
                           every graph with up to 6 vertices.
  code/solve_pysat.py      PySAT driver: solve, log a DRAT proof, decode a
                           SAT model into a verified witness record.
  code/solve_z3.py         independent z3 encoding (all ordered cyclic
                           sequences; optional sound degree symmetry break).
  code/verify_witness.py   second verifier for witnesses, different
                           algorithm (all Hamiltonian cycles per k-subset).
  code/exhaustive_geng.c   C exhaustive scan of geng output (graph6) with
                           bitmask adjacency; independent of all Python.
  code/run_exhaustive.sh   runs the eight exhaustive scans below.

Verified results
----------------

Notation N0 = (k-1)(n-1)+1, the conjectured value.

 (k,n)   N0   R(C_k,K_n)   certificate
 -----   --   ----------   -----------
 (3,3)    5       6        nauty exhaustive: no witness on 6 vertices,
                           unique witness C5 on 5; R(K3,K3)=6.  The
                           conjectured identity FAILS for (3,3) (known).
 (4,3)    7       7        nauty exhaustive: no witness on 7, 2 witnesses
                           on 6 up to isomorphism.
 (5,3)    9       9        nauty exhaustive: no witness on 9, 2 witnesses
                           on 8 up to isomorphism.
 (4,4)   10      10        nauty exhaustive: no witness on 10, 8 witnesses
                           on 9 up to isomorphism.
 (6,3)   11      11        SAT: UNSAT at 11 with a DRAT proof checked by
                           drat-trim; SAT witness at 10 independently
                           verified.

Each "no witness" statement is exhaustive over all graphs of the relevant
class, enumerated by nauty geng (all graphs, or a superset class: no C_k
implies the class passed).  Each witness is an explicit graph checked by
two independent programs, and the standard construction ((n-1) disjoint
copies of K_{k-1}) is verified for every listed pair (certificates/lower_*).

Undecided (recorded honestly, no bound claimed)
-----------------------------------------------

(5,4) at N = 13: lower bound 12 is proved by the standard construction;
the upper bound did not finish: Glucose4 with DRAT logging killed after
31m47s, Cadical195 timed out at 300 s, z3 with degree symmetry breaking
timed out at 280 s (logs/undecided_k5_n4_N13.txt, CNF kept).  Also not
attempted for lack of time: (7,3) at 13, (8,3) at 15, (6,4) at 16,
(5,5) at 17 and larger pairs.

Exact commands
--------------

  python3 code/ramsey.py selftest 6           # CNF vs verifier, all graphs N<=6
  ./code/run_exhaustive.sh                   # nauty exhaustive scans
  python3 code/ramsey.py lower k n out.json   # standard construction
  python3 code/ramsey.py cnf N k n f.cnf      # encode
  python3 code/solve_pysat.py f.cnf --solver glucose4 \
      --proof f.drat --out r.json             # needs python-sat
  drat-trim f.cnf f.drat                      # proof check
  python3 code/verify_witness.py witness.json # second witness verifier
  python3 code/solve_z3.py N k n              # independent z3 cross-check

Limits
------

  * No proof of the general conjecture; no new values claimed: these small
    cases are classical and the general statement has a claimed (refereed)
    proof in the literature.
  * SAT upper bounds are certified by DRAT proofs for the CNF at hand;
    the CNF encoding itself is validated by the exhaustive self-test on
    all graphs with at most 6 vertices, not formally verified.
  * The nauty scans are complete only for N <= 10 (feasible here).
  * No Lean development: the machine has 14 GiB RAM and the problem's
    formal statement is not part of this work.
