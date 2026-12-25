# Erdős problem #411 / OEIS A383044 computational extension

## Claim

Partial computational extension: all solutions `m` to

```
phi(m) + phi(m + phi(m)) = m
```

were computed exactly for `1 <= m <= 2^27 = 134,217,728`.

## Definition

For Euler's totient `phi`, a term is an integer `m` such that `phi(m)+phi(m+phi(m))=m`. OEIS: A383044. Erdős problem #411 relates this equation to iterated `g(n)=n+phi(n)`.

## Documented frontier

- OEIS A383044 b-file: 123 terms, last term `a(123)=16777216=2^24` (checked 2026-12-25).
- OEIS page: https://oeis.org/A383044
- b-file: https://oeis.org/A383044/b383044.txt
- Erdős problem #411: https://www.erdosproblems.com/411
- Steinerberger, arXiv:2504.08023.

No published later table beyond the 123-term b-file was found in this check.

## Method

C program `code/sieve_phi.c` computes Euler's totient for all `n <= 2*limit` using an exact phi sieve, then scans `m=1..limit` and tests `phi(m)+phi(m+phi(m))==m`. Since `m+phi(m) <= 2m` for `m>1`, sieving to `2*limit` is sufficient.

Run:

```
nice -n 10 ./code/sieve_phi 134217728 results/solutions_2p27.txt
```

Observed: `limit=134217728 N=268435456 solutions=141`, sieve 16.319 s, scan 2.164 s, total 18.483 s, maximum resident set size 1,050,068 KB. Single thread.

## Results

- Solutions in `[1,2^27]`: 141.
- Prefix `1..123` matches the OEIS b-file with 0 mismatches.
- The 123rd solution is `16777216=2^24`.
- New solutions beyond `2^24`: 18, listed in `results/new_terms.txt`.

New terms:

```
18350080, 20971520, 24641536, 25165824, 29360128, 33554432,
36700160, 41943040, 49283072, 50331648, 58720256, 67108864,
73400320, 83886080, 98566144, 100663296, 117440512, 134217728
```

Full list: `results/solutions_2p27.txt`.

## Independent verification

- `independent/verify_new.gp` uses PARI/GP direct factorization to compute `phi(m)` and `phi(m+phi(m))` for all 18 new terms. All returned `OK=1`.
- `independent/verify_subrange.c` uses trial division by primes up to `sqrt(2R)` and independently checks subranges. Checked:
  - `[16777216,18777216]`: 2 solutions, match.
  - `[100000000,101000000]`: 1 solution, match.
  - `[133217728,134217728]`: 1 solution, match.
- Prefix verification against OEIS b-file: 0 mismatches.

## Empirical observation

All 18 new terms fit the families listed by De Vlieger for terms `<=2^24`: `2^k`, `2^k*3`, `2^k*5`, `2^k*7`, `2^k*5*7`, and `2^k*47`. This remains an empirical observation, not a proof.

## Limitations

- Computation is exact but finite: only `m <= 2^27`.
- No proof of completeness beyond this range or of the observed families.
- Memory/time measurements are for the reported machine and run.
