# Erdős problem #411 / OEIS A383044 — follow-up computational extension to 2^28

## Claim (partial)

All solutions `m` to

```
phi(m) + phi(m + phi(m)) = m
```

were computed exactly for `1 <= m <= 2^28 = 268,435,456`, extending the
previous exact range `1 <= m <= 2^27 = 134,217,728`.

## Definition and documented frontier

- Definition: `m` such that `phi(m)+phi(m+phi(m))=m`; see OEIS A383044 and
  Erdős problem #411.
- OEIS A383044 b-file: 123 terms, last `a(123)=16777216=2^24`.
  URLs: https://oeis.org/A383044 , https://oeis.org/A383044/b383044.txt
- Erdős #411: https://www.erdosproblems.com/411
- Previous exact package in this repository (`41` / `411`): all 141 solutions
  in `1..2^27`, 18 new terms beyond `2^24`.

## Method

C program `code/sieve_phi.c` builds Euler's totient for all `n <= 2*limit`
using an exact phi sieve, then scans `m=1..limit` and tests
`phi(m)+phi(m+phi(m))==m`. Since `m+phi(m) <= 2m` for `m>1`, sieving to
`2*limit` is sufficient.

Run:

```
nice -n 10 ./code/sieve_phi 268435456 results/solutions_2p28.txt
```

Observed: `limit=268435456 N=536870912 solutions=147`, sieve 26.861 s,
scan 3.298 s, total 30.159 s, maximum resident set size 2,098,764 KB, one
thread, nice 10.

## Exact results

- Solutions in `[1, 2^28]`: **147**.
- Prefix `1..141` matches the previous `2^27` solution list with 0 mismatches.
- New solutions beyond `2^27` (6 terms):

```
146800640, 167772160, 197132288, 201326592, 234881024, 268435456
```

The `123rd` solution remains `16777216=2^24`; the OEIS b-file prefix `1..123`
matches with 0 mismatches. Full list: `results/solutions_2p28.txt`.

## Independent verification

- `independent/verify_new.gp` uses PARI/GP direct factorization to compute
  `phi(m)` and `phi(m+phi(m))` for all 6 new terms; all returned `OK=1`
  (`logs/verify_gp.log`).
- `independent/verify_subrange.c` uses independent trial division by primes
  up to `sqrt(2R)` and checks `[146700000,146800640]`; it finds only the
  solution `146800640`, matching the main scan (`logs/subrange_expanded.log`).
- Prefix `1..141` was compared directly against the previous `2^27` result
  file: 0 mismatches.

## Limitations

- Finite computation only: `m <= 2^28`; no claim beyond this range and no
  structural classification.

## Novelty statement

This extends the exact solution list for A383044 from the previous `2^27`
range to `2^28`, adding 6 verified terms, with independent PARI/GP and
trial-division checks.
