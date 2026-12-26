# Erdős #441 — exact g(N) for 1000 <= N <= 10000

## Claim

Exact values of g(N) (OEIS A068509), the largest size of A subset {1,...,N}
with lcm(a,b) <= N for all a,b in A, for 1000 <= N <= 10000:

- g(1000) = 34 (matches OEIS b-file).
- g(10000) = 107.
- 73 new jump points between 1000 and 10000; minimal N for each value k
  (35..107) is listed in results/intervals.csv.
- g(N) exceeds Erdős' proposed construction B by 1 to 3 for 7385 values of
  N in [1000,10000]; maximum excess 3 at N=1404 (g=42, construction=39).
- One extremal witness set for each jump N is in results/witnesses.txt.

## Method

Precompute all pairs (a,b) with 1 <= a < b <= 10000 and lcm(a,b) <= 10000
(176,991 pairs). Then g(N) is the maximum clique in the graph on vertices
1..N with edge (a,b) iff lcm(a,b) <= N, computed by Bron-Kerbosch with
bitset pivoting. Completeness: maximum clique of this graph equals g(N) by
definition. Run with nice -n 10, single-threaded, peak RSS < 80 MB.

The jump points were found by binary search: for each k = 35..107, the
smallest N in [1000,10000] with g(N) >= k. Since g(N+1)-g(N) <= 1, this
recovers every value.

## Verification

- OEIS A068509 b-file prefix N=1..1000: 0 mismatches.
- All 73 interval endpoints re-evaluated: 0 bad; transitions g(N_min-1)=g-1.
- All 73 witness sets satisfy pairwise lcm <= N and have size g(N).
- Negative/structural checks in verify.py; all pass (see logs/verify_output.txt).

## Novelty / Context

OEIS A068509 b-file covers N = 1..1000 only. The David Balsa submission
(erdosproblemaday, verified 2026-12-25) extended to N = 1104. This package
extends exact values to N = 10000 with witnesses. The asymptotic question
and non-optimality of Erdős' construction are known (Chen 1998, Chen-Dai 2007).

## Limitations

Only N <= 10000. Values with N > 10000 not computed. No asymptotic proof.
The problem remains open (disproved construction optimality; g(N) exact finite).

Sources (fetched 2026-12-26 UTC, SHA-256 in logs/source_sha256.txt):
- https://www.erdosproblems.com/441
- https://erdosproblemaday.com/problem/441
- https://erdosproblemaday.com/submission/3zgivf
- https://oeis.org/A068509
- https://oeis.org/A068509/b068509.txt
- https://mathmining.xyz
