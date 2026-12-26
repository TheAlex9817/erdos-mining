# Erdős #424 — A005244 (self-generating set): exact census up to 10^7

## Claim

For the self-generating set A (OEIS A005244) defined as the smallest set
containing 2 and 3 and closed under (a,b) -> a*b - 1 for distinct a,b,
we computed the exact image up to N=10^7:

- Attained values in [1,10^7]: 4,952,270.
- Missing integers in [1,10^7]: 5,047,730.
- Density attained: 0.4952270 (missing 0.5047730).
- No attained value is congruent to 1 mod 3 (trivial mod-3 obstruction);
  all 3,333,334 integers <=10^7 that are 1 mod 3 are missing.
- First missing values: 1, 4, 6, 7, 8, 10, 11, 12, 13, 15, ... (see results/first_missing.txt).

## Method

Dynamic programming in C++ (code/gen.cpp): isS[v] is true iff v is 2, 3, or
v+1 factors as d*e with d != e, d,e >= 2, and isS[d] and isS[e] both true.
Since any factor of v+1 is < v, a single increasing pass v=4..N suffices.
Uses a bytearray and trial-by-spf divisor enumeration; runtime ~3.6 s for N=10^7
on one thread; memory ~50 MB. Compiled with g++ -O2.

## Independent verification

- First 10,000 terms exactly match OEIS b-file A005244 (diff empty) up to 27,939.
- Independent Python reference (verify.py) recomputes the closure up to 200,000
  by trial division and matches the C++ counts (attained 83,779; missing 116,221)
  and the first 100 missing values.
- Mod-3 obstruction verified computationally up to 200,000 (no attained value 1 mod 3)
  and justified by induction.

## Reproduction

```sh
cd /home/alexis/Documentos/git/General/erdos/424
g++ -O2 -std=c++17 code/gen.cpp -o /tmp/opencode/424/gen
nice -n 10 /tmp/opencode/424/gen 10000000   # -> results in stdout
python3 verify.py
```

## Context / novelty

Known before:
- OEIS A005244 b-file: 10,000 terms, last value 27,939 (https://oeis.org/A005244/b005244.txt).
- Erdős problem page: https://www.erdosproblems.com/424 (open; asks positive density).
- erdosproblemaday submission nfa8a9 (2026-11-30, anonymous, VERIFIED partial):
  claims the set has natural density exactly 2/3 via Lean; reports counts matching
  the OEIS b-file and density 0.542940 at 4*10^9. No human-reviewed prose proof.
- MathMining: one row for problem 424 (anonymous, PARTIAL, VERIFIED), not in NOORIG.

Our contribution: exact attained/missing counts and residue breakdown up to 10^7,
first missing values, and an independent Python verifier. These aggregate counts
are not in the OEIS b-file (10,000 terms) and extend the published finite data.
They do not resolve the open density question.

## Limitations

- Finite prefix only; no proof about infinite density.
- Density 0.495 at 10^7 is far below the conjectured 2/3; convergence is slow.
- Verified against the OEIS b-file (10,000 terms) and an independent Python
  implementation up to 200,000, not a full independent recomputation at 10^7.
