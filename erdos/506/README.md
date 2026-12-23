# Erdos #506 -- PARTIAL computational results

**Status: PARTIAL.** Exact, independently cross-checked computations over a
restricted but exhaustively searched family of configurations. This does NOT
settle f(n); it certifies upper bounds and confirms the counting convention.

Convention: f(n) = minimum number of distinct circles through >= 3 of n points,
over point sets that are not all collinear and not all concyclic (see body.txt).

## What was done
- `code/countlib.hpp`: exact circle key a(x^2+y^2)+b x+c y+d=0, integers,
  gcd-normalized, sign-normalized. No floating point.
- `code/search_grid.cpp`: exhaustive enumeration of ALL n-subsets of the
  g x g integer grid, exact circle counts, degenerate sets filtered out
  (all-collinear / all-concyclic). This is a restricted family, so results are
  UPPER bounds on f(n) (a witness is found, no lower bound is claimed).
- `code/verify_exact.py`: independent verifier, different representation
  (circle centre and squared radius as exact Fractions), re-counts every
  circle and checks each circle really holds >= 3 of the points.

## Results (logs/)
| n | grid | exhaustive over | best count found | log |
|---|------|-----------------|------------------|-----|
| 7 | 6x6  | C(36,7)=8,347,680 sets  | 13 | logs/search_n7_g6.log |
| 8 | 5x5  | C(25,8)=1,081,575 sets   | 18 | logs/search_n8_g5.log |
| 8 | 6x6  | C(36,8)=30,260,340 sets  | 18 | logs/search_n8_g6.log |

Witness for n=8 with 18 circles: (0,2),(0,5),(1,3),(1,4),(2,3),(2,4),(3,2),(3,5)
(certificates/configs.json, 19 witnesses in the log). The C++ and Python counts
agree exactly (18), and Python confirms every one of the 18 circles contains at
least 3 of the 8 points (logs/verify_n8.log).

Consistency with prior work: the known report (Jul 31 2026) gives f(7)=11 and
12 <= f(8) <= 18. Our n=8 upper bound 18 matches; our grid search does NOT reach
the 11 for n=7, which shows that optimal n=7 configuration is not a 6x6-grid subset.
No novelty is claimed.

## Limits (honest)
- Only upper bounds were computed: the grid family is restricted, so 13 and 18
  do not prove f(7)>=13 or f(8)>=18. The known lower bound 12 <= f(8) was NOT
  re-verified here.
- A combinatorial exact-cover lower-bound search (partition all triples into
  line blocks and circle blocks, minimising the number of circle blocks) was
  designed but not completed inside the 20-minute budget. That is the natural
  next step to get rigorous lower bounds.
- Budget used: 4 threads (OpenMP), < 2 GB RAM, < 20 min wall. Nothing left running.

## Reproduce
    g++ -O2 -march=native -fopenmp -o code/search_grid code/search_grid.cpp
    OMP_NUM_THREADS=4 ./code/search_grid 8 6
    python3 code/verify_exact.py certificates/configs.json
