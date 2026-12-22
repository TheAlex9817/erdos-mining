# Erdős #7 — odd covering systems with all moduli at most 17

Problem (erdosproblems.com/7): is there a covering system of Z with distinct odd moduli > 1?

Result (exact finite verification, PARTIAL): there is no covering system of Z with distinct odd moduli all at most 17. The general problem remains open.

## Why checking one maximal set suffices

Let T_M be the set of all odd integers m with 3 <= m <= M. If a subset S of T_M covers Z with some residue classes, then assigning arbitrary residues to the extra moduli T_M \ S produces a covering system with modulus set T_M. Equivalently, no subset of T_M covers Z if T_M itself does not cover Z. Thus deciding T_M decides the existence of any odd covering system with all moduli <= M.

For M = 17, T_17 = {3,5,7,9,11,13,15,17}, lcm = 765765, and sum_{m in T_17} 1/m = 1.080623951212... > 1.

## Exact computation

`src/check_full.py 17` calls the exact backtracking solver in `src/oddcover.py` on T_17. The solver:
- represents the uncovered residues modulo L = 765765 as a bitset;
- branches on the lowest uncovered residue r (in any solution r is covered by some modulus m, forcing the residue class r mod m);
- applies the exact density test sum 1/m and the exact pairwise-coprime/equality shortcuts;
- uses exact integer arithmetic only.

Output (`out/check_full_17.txt`):

    M=17 moduli=[3, 5, 7, 9, 11, 13, 15, 17] L=765765 sum=1.080623951212 nodes=2279 timed_out=False time_s=1.850
    UNSAT: no odd covering system with all moduli <= 17

There was no timeout and no node cap. The solver returned UNSAT after 2279 nodes.

## Controls

`python3 src/oddcover.py selftest`: 18 checks, 0 failures. This includes finding and independently verifying the classical even covering system {0 (mod 2), 0 (mod 3), 1 (mod 4), 5 (mod 6), 7 (mod 12)} and agreeing with exhaustive brute force on small sets.

`python3 src/validate.py`: 34 cases, 0 mismatches between brute force, bitset backtracking and the inclusion-exclusion/Z3 encoding (including one SAT control re-verified exhaustively).

Reproduce:

    cd erdos/7
    python3 src/oddcover.py selftest
    python3 src/validate.py
    python3 src/check_full.py 17

## What is not proved

- Only moduli <= 17 are excluded. The general Erdős #7 problem remains open; in particular, no claim is made for moduli >= 19 or for unbounded moduli.
- The earlier exploratory report `MINI-INFORME.md` discusses other bounded searches; this note does not rely on those broader claims.
