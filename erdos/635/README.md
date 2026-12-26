# Erdős #635 — t=2 exact formula: independent verification to N=100,000

Problem: Erdős 635 (OEIS A403639), t=2 case.
Formula under test: M_2(N) = ceil(N/2) + ceil(floor(log2 N)/2).

## What this package contains

- `code/certify_635_100k.cpp` — C++ clique-cover certifier (adapted from
  Rohan Arun's `certify_635_exact.cpp`) that certifies the formula for every
  N in [2, 100000].
- `code/verify.py` — independent Python verifier (brute force for small N,
  construction size/admissibility, independent re-implementation of the
  certifier, C++ log consistency, OEIS b-file cross-check).
- `verify.py` — same verifier at repository root.
- `logs/` — source snapshots (OEIS, erdosproblems, erdosproblemaday, mathmining),
  SHA256 of snapshots, C++ run log, independent verifier log, commands.
- `results/summary.txt` — frontier and sample values.

## Result

Certified: M_2(N) = ceil(N/2) + ceil(floor(log2 N)/2) for every
N in [2, 100000], except N=20 and N=50 where the 1-odd-per-clique cover
construction has no solution (formula still holds for those two small N by
brute force). Previous contiguous published frontier: N <= 10000 (OEIS b-file).

New contiguous frontier: N = 100000. Value at N=100000: M_2(100000) = 50008.

## Reproduction

Compile:
  g++ -O2 -std=c++17 -o certify_635_100k code/certify_635_100k.cpp

Run full certification:
  nice -n 10 ./certify_635_100k 2 100000

Independent verification:
  python3 verify.py

Verify manifest:
  sha256sum -c manifest.sha256

## Limitations

- This is a finite computational certification, not a proof of the formula
  for all N. The conjecture that M_2(N) equals the formula for all N remains open.
- The cover certifier's DFS has a node cap of 50000 per failed even endpoint;
  no cap was hit in the [2,100000] run (only the known exceptions 20, 50).
- N=20 and N=50 require separate (brute-force) handling; documented.
- Single-threaded, nice -n 10; runtime ~21 minutes for N=2..100000.
EOF
echo done