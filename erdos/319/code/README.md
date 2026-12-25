# Code in this package

## `active_filter.py`

Python 3 implementation of the p-adic active-denominator filter.  It implements
the `core.py` logic of the public `jcorrochanoj/erdos-problems` repository
(`erdos-319`), reproduced here so the active set used by the upper-bound run can
be inspected and regenerated.

Usage:

```bash
python3 active_filter.py 108 109 110 112 114 115 117 119 120
```

The output was saved in `logs/active_sets.txt`; `results/active108.txt` is the
active list used by the partial N = 108 attempts (no upper-bound proof was
completed).

## `upper_bound_solver.cpp`

Exhaustive search for a minimal signed-reciprocal-sum set of size at least K.
It is adapted from the public `bloques.cpp` of `jcorrochanoj/erdos-problems`
(`erdos-319/src/bloques.cpp`), which was the search program behind the prior
verified frontier through N = 107.

The adaptation replaces the original meet-in-the-middle `primitive()` check by
an exact pruned subset-sum DP using `unordered_map`; this keeps memory use well
under 4 GB for sets of ~57–71 terms while preserving the exact primitivity
test (sum zero and no nonempty proper zero-sum subset).

It also adds an optional `FORCE_N` environment variable.  When set, the block
containing denominator `FORCE_N` keeps only options that use that denominator,
and the search cannot skip that item; candidate solutions are also required to
contain a term with absolute value `FORCE_N`.  Since the verified prior
frontier rules out size-57 sets for `N <= 107`, every size-57 set at `N = 108`
must contain 108, so forcing 108 is a sound reduction of the search.

Build and run:

```bash
g++ -O3 -march=native -flto -funroll-loops -fomit-frame-pointer -fopenmp -pthread \
    -o /tmp/opencode/319/upper_bound_solver upper_bound_solver.cpp
/tmp/opencode/319/upper_bound_solver 2520 57 2 1200 $(cat ../results/active108.txt)
# forced N=108 attempt (partial only; see logs/):
FORCE_N=108 /tmp/opencode/319/upper_bound_solver 2520 57 2 3600 $(cat ../results/active108.txt)
```

Arguments: `L0 K threads time_limit_seconds denominator_list...`.
The program prints the block decomposition, progress percentages, and finally
`INFEASIBLE` (exhausted with no valid set of size >= K), `FOUND <terms>`, or
`TIMEOUT`.  `INFEASIBLE` means that no primitive zero-sum set of size >= K
exists in the supplied active denominator list.  The N=108 K=57 runs in this
package were stopped before completion and are not claimed as certificates.
