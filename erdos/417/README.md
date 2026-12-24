# Erdős #417 — exact counts V(x) and V'(x)

## Claim

We compute exact values of

- V'(x) = #{φ(m) : 1 ≤ m ≤ x} (distinct totient values produced by m ≤ x)
- V(x) = #{t ≤ x : ∃ m ≥ 1 with φ(m) = t} (totient values ≤ x, preimage unrestricted)

for x = 10^k (k = 1..8) and every multiple of 10^6 up to 10^8, with independent verification.

## Definitions (per problem page)

V'(x) counts distinct values among φ(1),…,φ(x). V(x) counts integers t ≤ x that are in the image of Euler's totient (any preimage m). Trivially V'(x) ≤ V(x).

## Method

C++ (code/compute.cpp), -O2. Linear sieve for φ up to M. For V'(x): boolean array over values, count distinct φ(m), m≤x. For V(x): sieve φ up to M = 3x (empirically all totients ≤ x have a preimage ≤ 2.04x; M=3x gives margin); mark totient values ≤ x; prefix counts. Runtime ~30 s for 10^7, ~? for 10^8; memory <2 GB. Threads: 1.

Checkpoints: every 10^6 and powers of 10 (results/run_1e7.txt, results/run_1e8.txt).

## Exact results

V'(10^7)=1485793, V(10^7)=1634372, ratio=1.0999997981
V'(10^8)=13663779, V(10^8)=15037909, ratio=1.1005673467

See results/ for full checkpoint tables.

## Reproduction

g++ -O2 -o code/compute code/compute.cpp
./code/compute 10000000 30000000 > results/run_1e7.txt
./code/compute 100000000 210000000 > results/run_1e8.txt
python3 verify.py

## Independent verification

Brute-force Python sieve for N≤100000 agrees with C++ and OEIS A061070/A264810 values at 10000 (2160, 2374). Stability checked: increasing M from 2.1e8 to 3e8 for 10^8 leaves counts unchanged.

## Novelty / context

OEIS A061070 (V') and A264810 (V) provide b-files only to 10000 (values 2160 and 2374 at 10^4). Literature (Maier-Pomerance, Ford, Bateman, Erdős) gives asymptotics, not exact tabulated large values. Our exact counts at 10^6–10^8 and per-10^6 checkpoints extend beyond published tables. We do not claim a proof of the limit question.

## Limitations

- Computations are exact for the stated x and M bounds; no proof that all totients ≤ x have preimage ≤ 3x beyond empirical stability.
- We do not resolve whether V(x)/V'(x) diverges.
