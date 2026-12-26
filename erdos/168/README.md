Erdős problem 168 — corner-free subsets of 3-smooth numbers
==========================================================

Problem: F(N) = largest subset of {1,...,N} with no {n,2n,3n}.
Reduction: order 3-smooth numbers d_i=2^a 3^b; f(k) = largest subset of
first k with no corner (a,b),(a+1,b),(a,b+1). Then F(N) recovered from
increments. OEIS A057561 / A004059.

This package extends the exact smooth-prefix table from the published endpoint
f(5000)=3335 through f(5100)=3400 (101 consecutive rows), with zero-gap
SCIP minimum-vertex-cover certificates at selected flat steps and constructive
witnesses at every step, independently verified.

Frontier (selected):
  k=5000 f=3335 (published endpoint, reproduced)
  k=5020 f=3347 (EPD frontier, reproduced)
  k=5100 f=3400 (new)

Code map:
  code/compute.py  SCIP-based exact frontier computation (2 threads).
  code/verify.py    Independent solver-free verification of all witnesses and
                   SCIP transcripts.
  code/b004059.txt Published A004059 b-file (endpoint 3335 5000).

Results:
  results/results.json              structured rows, methods, solver stats.
  results/independent_k*.txt       witnesses (one point per line).
  results/scip_k*.log              SCIP transcripts.
  results/b004059_extension.txt    new A004059 rows.

Verification:
  /usr/bin/python3 code/verify.py --bfile code/b004059.txt --artifacts results
  -> PASS: k=5000..5100; 101 witnesses; 497355 corner checks.

Limitations:
  Floating-point SCIP upper bounds (no exact-arithmetic/DRAT certificate).
  Does not resolve the density constant or irrationality question.
