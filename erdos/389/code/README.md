# Code

- `exact_scan.c` — self-contained exact exhaustive scanner for Erdős #389
  written for this package. Uses the necessary large-prime obstruction
  (`p > a`, `p | N-r`, `2r < a`, `p^2 > 2(N-r)` implies `D_p=-1`) to filter
  all integers in a range via a segmented sieve, then checks each surviving
  candidate exactly by factoring the block `N-r` (`r<a/2`) and evaluating
  Legendre valuations at every prime divisor. Supports single `n` or pair
  `n,n+1` (`--pair`) and single-witness check (`--witness N`).
- `e389_sieve_reference.c` — unchanged copy of Leandre Jack's public
  governor-sieve implementation
  (`github.com/leandrejack-afk/erdos-computations`, directory `e389`,
  file `e389_sieve.c`, fetched 2026-12-25), used as the second, differently
  implemented exhaustive engine for cross-checks and n=22,23 reproduction.
  It is not our code; see its header comment for usage and soundness notes.
- `verify.py` — stdlib-only independent arithmetic/log verifier for the
  result table and logs.

Compile:

```sh
cc -O3 -march=native -std=c11 -o exact_scan exact_scan.c -lm
cc -O3 -march=native -std=c11 -pthread -o e389_sieve e389_sieve_reference.c -lm
```
