# Erdos #436 / OEIS A000445: computational lower bound for a(10) = Lambda(10,2)

New partial computational result (2026-12-25): the completely multiplicative
mod-10 coloring with chi(3)=chi(5)=0 and chi(q)=1 for every other prime has no
pair of consecutive zeros below 1,200,000,000. Hence, by the standard
Kummer/Chebotarev transfer for k=10 (condition chi(5) even is satisfied),

    Lambda(10,2) = a(10) >= 1,200,000,000.

Previously documented frontier for a(10): a(10) >= 22,458,303 (Brillhart,
Lehmer, Lehmer 1964, as recorded in guillochon/oeis-results README). Exact
a(2..8) are 9, 77, 1224, 7888, 202124, 1649375, 1508324 (OEIS A000445);
a(9) >= 550,000,096 (Guillochon, Nov 2026). No later a(10) bound was found in
the sources checked. This is a lower bound only; the exact value and any
upper bound are open here.

## Files

- `code/beam_search.cpp` - compute/evaluate program: global prime-power sieve
  for chi mod k plus exception-set beam search. Final evaluation command:
  `./beam2 10 1200000000 1 0 - 3:0 5:0` (binary name `beam2` from compile).
- `independent_verification/verify.c` - independent verifier, different
  implementation: segmented sieve with explicit cofactor division; checks every
  n in [1, 1200000000] and every pair r,r+1 with r < 1200000000.
- `logs/` - commands and observed outputs (`compute_k10_1.2e9.log`,
  `search_k10.log`, `verify_k10_1.2e9.log`).
- `results/witness_k10.txt` - witness rule and checked bound.
- `body.txt` - claim, checks, limitations, context, ending `claim=partial`.

## Reproduce

Compile and run (single thread, nice -n 10):

```
g++ -O3 -march=native -std=c++17 -o code/beam2 code/beam_search.cpp
/usr/bin/time -v nice -n 10 ./code/beam2 10 1200000000 1 0 - 3:0 5:0

gcc -O3 -march=native -o independent_verification/verify independent_verification/verify.c -lm
/usr/bin/time -v nice -n 10 ./independent_verification/verify 1200000000
```

Observed compute resources: elapsed 1:53.96, user 110.12 s, max RSS
1,411,612 KB (~1.38 GiB), one thread. Independent verifier memory is ~7 MB.

## Frontier sources checked (live, 2026-12-25)

- https://mathmining.xyz - parsed `const RAW` (1712 entries) and `const NOORIG`.
  Only problem-436 entry: `r8ahdb|436|2026-12-13|Jonathan Agustin|PARTIAL|PARTIAL`;
  `r8ahdb` is absent from NOORIG. That entry concerns Lambda(k,3).
- https://www.erdosproblems.com/436 - problem statement and known values.
- https://oeis.org/A000445 and https://oeis.org/A000445/b000445.txt - terms
  n=2..8, b-file max n=8 (a(8)=1508324).
- https://erdosproblemaday.com/problem/436 ,
  https://erdosproblemaday.com/report/436 ,
  https://erdosproblemaday.com/submission/r8ahdb - Lambda(k,3) partial results.
- https://proofxiv.org/problems/erdos-problem-436-runs-of-three-consecutive-k-th-power-residues-for-odd-k
  - Lambda(5,3) >= 3,669,607,237 (Sufiyanov Dec 2026); Lambda(7,3) >= 9,999,999.
- https://guillochon.github.io/consecutive-residues/ and
  https://github.com/guillochon/oeis-results/tree/main/A000445/README.md - a(8)
  exact, a(9) >= 550,000,096, a(10) >= 22,458,303 (BLL 1964, R(5) even).

## Limitations

Lower bound only; no exact a(10), no upper bound, no optimality proof. The
Kummer/Chebotarev realizability transfer is reasoned by hand (Q(zeta_5) has
class number 1 and sqrt(5) in the field, giving the sole relation 5^5 =
(sqrt(5))^10, i.e. chi(5) even) and is not formalized. The 1964 BLL a(10)
bound was read from the secondary Guillochon README, not the original paper.
See `body.txt` for the full "What we checked" / "Not checked" list.
