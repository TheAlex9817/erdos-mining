# Provenance of `exact_core.c`

`exact_core.c` is the single-threaded reflected-core exhaustive search used for
the diameter-exclusion run logged in `logs/exact_22_170.log` (or the actual
logged filename).  Its algorithm follows the reflected-core reduction and
C implementation published by Juan Beltran's submission `xa63rk` repository
`Mandrilsquad1441/erdos-resultados`, path `erdos864/codigo/core1b.c`, fetched
2026-12-25 (raw URL:
https://raw.githubusercontent.com/Mandrilsquad1441/erdos-resultados/main/erdos864/codigo/core1b.c
).

The source is included unmodified (byte-for-byte copy) so that the logged run
is reproducible.  It was compiled with `gcc -O3 -march=native` and run with
`nice -n 10`, one thread.  Independent checks of the definition and of small
cases are in `verify.py` and `code/greedy_search.py`.
