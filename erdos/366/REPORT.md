# Erdős #366: n 2-full and n+1 3-full

**Question.** Is there n > 0 such that n is 2-full and n+1 is 3-full?
(m is k-full iff p | m => p^k | m for every prime p.)

**Result of this run.** No witness with 0 < n < 10^18. Every 3-full m <= 10^18
was generated and every m-1 was tested exactly for 2-fullness; none passed.

Labels:
- **PROBADO / EXACTO**: "no witness below 10^18" -- exhaustive enumeration,
  exact integer arithmetic, two independent implementations.
- **LITERATURA**: the problem is open; the survey page notes that ABC would
  imply finiteness, and that consecutive powerful pairs are documented
  complete below 10^22.
- **ABIERTO**: whether any witness exists.

## Status in the literature

From `erdos/survey/pages/366.txt` (read-only; SHA-256
`d9755971b0a410363801033145aed28988e5d9803d9339551976fb26e8d4ed7f`):
this is Erdős #366. The page documents the *reverse* examples:
8 = 2^3 is 3-full and 9 = 3^2 is 2-full; 12167 = 23^3 and
12168 = 2^3*3^2*13^2. Erdős and Graham asked whether (8,9) is the only such
pair. The page also notes that (by OEIS A060355) consecutive powerful pairs
have no further examples below 10^22, and that ABC would imply only
finitely many n. A witness in our direction is in particular a pair of
consecutive powerful numbers, so the literature range (10^22) is larger
than the range swept here: this computation is an independent verification,
not a new record.

## Files

- `sweep.py` -- exact reference implementation (Python 3, stdlib only):
  deterministic Miller-Rabin for n < 2^64, Pollard-Brent rho.
- `sweep.c` -- exact 64-bit implementation (C11, `unsigned __int128`
  products), for the large bounds.
- `verify.py` -- independent certification by plain trial division.
- `run_all.sh` -- runs everything.
- `sweep_B_1e18.log` -- raw output of the main sweep.

## Exact commands and key output

    cd /home/alexis/Documentos/git/General/erdos/366

    python3 sweep.py 10000000000 1000000000000
    gcc -O2 -std=c11 -Wall -Wextra -o sweep sweep.c
    ./sweep check 10000000
    ./sweep A 10000000000
    ./sweep A 1000000000000
    ./sweep B 1000000000000
    ./sweep B 1000000000000000000 | tee sweep_B_1e18.log
    python3 verify.py

Key output of the main sweep:

    mode B: bound 1000000000000000000
      3-full m generated: 7181136 entries, 4480253 distinct
      witnesses: 0
    elapsed: 54.51 s CPU

Key output of the reference implementation:

    == direction A: all 2-full n <= 10000000000, test n+1 for 3-full ==
      generated 214122 2-full numbers
      witnesses: none
    == direction B: all 3-full m <= 1000000000000, test m-1 for 2-full ==
      generated 41136 3-full numbers
      witnesses: none

## Why the search is exhaustive  [PROBADO]

Every k-full m has a representation m = a^2 b^3 (k=2) or m = a^3 b^4 c^5
(k=3), because every exponent e >= k is a non-negative combination of the
bases: for {2,3}: 2, 3, 4=2*2, 5=2+3, and all e >= 2 follow; for {3,4,5}:
3, 4, 5, 6=3*2, 7=3+4, 8=4*2, 9=3*3, 10=5*2, and all e >= 3 follow. The
generators loop over every (a,b[,c]) whose product is <= N, so every k-full
number <= N is produced at least once; sorting and deduplicating leaves
exactly the k-full set (verified against a sieve up to 10^7).

A witness needs n 2-full and n+1 3-full. Since 3-full implies 2-full, it
suffices to enumerate every 3-full m = n+1 <= N and test m-1 for 2-fullness;
this covers every witness with n < N.

## Why the tests are exact  [EXACTO]

- Deterministic Miller-Rabin with the 12 fixed bases {2,...,37} is a proof
  for every n < 2^64 (established bound 3.3*10^24).
- Pollard-Brent rho returns genuine factors; the perfect-square/cube
  shortcuts are accepted only when s*s == r or c*c*c == r holds exactly.
- The Python and C implementations share no code, and the predicates were
  compared against smallest-prime-factor sieve exponents for all x <= 10^7
  (C) and x <= 2*10^5 (Python): full agreement for k in {2,3}.
- `verify.py` factors by plain trial division only.

## Cross-checks

| check | range | outcome |
|---|---|---|
| predicates vs SPF sieve | x <= 10^7 (C), x <= 2*10^5 (Py) | agree, k in {2,3} |
| generator sets vs sieve sets | 10^7 | 6553 2-full, 713 3-full: equal |
| C vs Python counts | A at 10^10; B at 10^12 | 214122; 41136: equal |
| direction A vs direction B | 10^12 (C) | 0 witnesses in both |
| control pairs, trial division | -- | (8,9), (12167,12168), (288,289) certified |
| reverse examples: m 3-full, m+1 2-full | 10^10 | exactly (8,9), (12167,12168) |
| consecutive powerful pairs | 10^8 | 8, 288, 675, 9800, 12167, 235224, ... (A060355 prefix) |

## Runs

| program | mode | bound | distinct candidates | witnesses | time |
|---|---|---|---|---|---|
| sweep.py | A: 2-full n, test n+1 | 10^10 | 214122 | 0 | 6.5 s |
| sweep.py | B: 3-full m, test m-1 | 10^12 | 41136 | 0 | 3.0 s |
| sweep.py | B | 10^13 | 90619 | 0 | 5.3 s |
| sweep | check (all x, k in {2,3}) | 10^7 | -- | agree | 11.8 s |
| sweep | A | 10^10 | 214122 | 0 | 0.27 s |
| sweep | A | 10^12 | 2158391 | 0 | 3.4 s |
| sweep | B | 10^12 | 41136 | 0 | 0.10 s |
| sweep | B | 10^18 | 4480253 | 0 | 54.5 s |

("distinct candidates" = k-full numbers after deduplication; at 10^18 the
generator pushed 7181136 representations before deduplication.)

## What is NOT proved  [ABIERTO]

- Whether a witness exists at all: open. Nothing here decides it; ABC would
  imply finiteness (LITERATURA).
- Nothing is claimed above 10^18. The implementation is 64-bit and cannot
  exceed ~1.8*10^19 without 128-bit arithmetic; a 10^19 sweep was started
  and stopped after 6m46s CPU without concluding.
- The A060355 completeness claim below 10^22 is literature and was not
  re-derived here.
- A negative sweep is evidence, not a proof: it says nothing about n >= 10^18.

## Reproduction

    cd /home/alexis/Documentos/git/General/erdos/366
    ./run_all.sh

Environment: Linux, Python 3 (stdlib only), gcc (C11), no external
libraries. All work is confined to this directory.
