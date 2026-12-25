# Erdős problem #1074 / OEIS A064164 — EHS numbers (computational partial result)

## Claim (partial)

Extended the known EHS terms beyond k=139 by certifying 34 additional values of k in [141,200]
for which k!+1 has a prime factor p with p mod k != 1. Twenty-seven values in the same range
remain unresolved (no prime factor below 10^6 found, or all small factors are 1 mod k with an
unfactored cofactor). No complete factorization was achieved for the unresolved cases, so this
is a partial, non-contiguous extension.

## Definition

EHS numbers (OEIS A064164): integers k such that there exists a prime p with p | k!+1 and
p not congruent to 1 modulo k. Complement A064295: k such that every prime factor of k!+1 is
1 mod k (includes A002981, k with k!+1 prime). Reference: Hardy and Subbarao,
"A modified problem of Pillai and some related questions", Amer. Math. Monthly 109 (2002).

## Documented frontier (before this work)

- A064164 b-file: 120 terms, first 8, last 139.
- A064229: smallest associated prime p for each of the 120 terms.
- A064295: complement (19 listed terms up to 116).
- A002981: k with k!+1 prime.
- Mishima factor tables for n!+1 up to n=100 (complete); beyond 100 not completely factored in
  that source.
- URLs: https://oeis.org/A064164, https://oeis.org/A064164/b064164.txt,
  https://oeis.org/A064229/b064229.txt, https://oeis.org/A064295/b064295.txt,
  https://oeis.org/A002981/b002981.txt.

## Method

For each k in 140..200, computed k!+1 and factored it by trial division up to 10^6 using
PARI/GP `factor(n, 1000000)`. Any prime factor p < 10^6 with p mod k != 1 certifies k as EHS.
Primality of such p was certified by deterministic trial division (all witnesses < 10^6) and
divisibility p | k!+1 was checked exactly with Python integers. Values with no such small factor
(or only small factors 1 mod k and an unfactored cofactor) are marked unresolved; no claim of
exclusion is made for them.

Commands (run with `nice -n 10`, at most 2 threads, under 4 GB RAM):

- PARI/GP trial division: `factor(n, 1000000)` for n = k!+1, k=140..200.
- Python verification: deterministic trial-division primality and exact divisibility `math.factorial(k)+1 % p == 0`.

## Results

New certified EHS terms (k, witness p):

141 12373, 142 5813, 143 28949, 144 227, 145 1151, 146 4219, 148 16111,
149 130973, 151 463, 153 251, 158 2879, 159 1847, 160 10133, 161 163517,
162 823, 165 227, 167 563, 172 2069, 173 401, 174 2371, 177 271, 181 3271,
188 557, 189 647, 190 8537, 191 569, 192 1117, 193 6121, 194 12907, 195 28109,
196 32423, 198 389, 199 967667, 200 1553.

(34 terms.)

Unresolved k (no certified witness found under the above method):
140, 147, 150, 152, 154, 155, 156, 157, 163, 164, 166, 168, 169, 170, 171,
175, 176, 178, 179, 180, 182, 183, 184, 185, 186, 187, 197.

## Independent verification

- `independent_verification/verify_new_terms.py` re-checks all 34 witnesses: isprime(p),
  (k!+1) mod p == 0, p mod k != 1. Result: 34/34 OK.
- Prefix check against the 120-term b-file: count 120, sorted, last 139; first 10 A064229 witnesses
  verified (prime, divides k!+1, not 1 mod k).

## Limitations

- Trial division only up to 10^6; unresolved cases may have larger non-1-mod-k factors or be genuine
  exclusions. No complete factorizations were obtained for k >= 140.
- Probable-prime status was not used as proof; all witnesses are certified by deterministic trial division and are < 10^6.
- Results are non-contiguous; do not claim a full extension of A064164 past 139.

## Novelty statement

These 34 witnesses are, to the best of our search of OEIS b-files and Mishima's tables, not
previously published for k > 139. They are partial computational results, not a complete extension.

## Files

- code/: scripts.
- results/: new_terms.json, unresolved.json, b064164_prefix.txt.
- logs/: batch_trial_division.out.
- independent_verification/: verify_new_terms.py.
