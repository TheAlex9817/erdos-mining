# erdos/lib -- common exact-verification library

Small, exact, tested building blocks shared by the Erdos workers. This P1
delivery adds the library only: **no existing engine was modified**. All work
is inside `erdos/lib/` and there are no commits.

Everything is exact integer arithmetic. There is no floating point in the
C++ headers or in the Python module.

## Layout

```
erdos/lib/
  include/erdos/bitset_graph.hpp   graphs on n <= 128 vertices (64-bit bitsets)
  include/erdos/exact.hpp          exact rationals on __int128, checked overflow
  include/erdos/parallel.hpp       deterministic std::thread case sweeps
  include/erdos/stats.hpp          integer counters + stable JSON output
  tests/check.hpp                  tiny CHECK/CHECK_EQ/CHECK_THROW harness
  tests/test_*.cpp                  C++ tests (4 binaries)
  tests/Makefile                    build + run
  py/verify_common.py              exact small-graph verifier (stdlib only)
  py/test_verify_common.py         unittest suite (17 tests)
  examples/verify813_witness.cpp   integration example for Erdos #813 h(18)
  logs/                            real command output from this session
  README.md
```

Requirements: C++17 with `__int128` (GCC or Clang on a 64-bit target; tested
with GCC 16.2.1) and pthreads; Python 3 (tested with CPython 3.15.2). No
third-party dependencies.

## API summary

### `bitset_graph.hpp`

* `Bits` -- fixed 128-bit set: `below(n)`, `range(lo, hi)`, `singleton(i)`,
  `test/set/reset/flip`, `count/first/next/any/none`, `& | ^ ~ -`, `==`.
* `BitsetGraph` -- simple undirected graph on `n <= 128` vertices:
  * mutation: `add_edge`, `remove_edge`, `clear_edges`
  * queries: `has_edge`, `degree`, `edge_count`, `neighbors`, `edges`,
    `complement`
  * triangles: `has_triangle_in(set)`, `has_triangle`, `is_triangle_free`,
    `triangle_count`
  * cliques and independence: `has_clique(k)`, `clique_number`,
    `has_independent_set(k)`, `independence_number`, `is_K_free(t)`
  * property P: `has_triangle_free_set(k)`, `every_k_set_has_triangle(k)`
  * I/O: `from_edges`, `from_edge_list(n, text)`, `to_edge_list`
* Errors are explicit: `std::out_of_range` for vertices outside `[0, n)`,
  `std::invalid_argument` for self-loops, duplicates, malformed tokens and
  `n` outside `[0, 128]`.
* `clique_number`, `has_triangle_free_set` and friends are exact but
  exponential in the worst case; they target the small `n` of these problems.

### `exact.hpp`

* `i128`/`u128`, `kI128Max`/`kI128Min`, `to_string(i128)`, `parse_i128(s)`.
* Checked arithmetic: `checked_add/sub/mul/neg` (return `false` on overflow)
  and throwing `add_checked/sub_checked/mul_checked`.
* Integer helpers: `gcd_i128`, `floor_div`, `ceil_div`.
* `Rational` -- normalized (`den > 0`, `gcd = 1`), comparable, `+ - * /`,
  `floor`, `ceil`, `round_half_even`, `parse`, `to_string`.
* `Interval` and `round_outward(x, quantum)` -- exact outward rounding to a
  quantum grid.
* Representable magnitudes are at most `2^127 - 1`; results that would
  overflow throw `std::overflow_error` instead of wrapping silently.

### `parallel.hpp`

* `Partition::{kRoundRobin, kContiguous}` and `partition_bounds(total,
  parts, part)` (disjoint blocks covering `[0, total)` exactly once).
* `NodeResult<R>`, `WorkCounters`, `SweepOutput<R>`.
* `parallel_map_ordered(cases, threads, fn, policy)` -- results are indexed
  like the input, so the output vector is identical for 1, 4 or 8 threads.
* `parallel_sweep(...)` -- same plus deterministic per-case node counts.
* `parallel_for(count, threads, fn)` -- dynamic work stealing; `fn` must
  write only its own index to stay deterministic.
* Worker exceptions are captured and rethrown on the caller thread after all
  threads join (no `std::terminate`).

### `stats.hpp`

* `Stats` -- `add/set/has/get/merge/total/clear`, `to_json()` (one line,
  sorted keys), `to_json_pretty()`; `operator+=`.
* `json_escape` and `Stopwatch` (integer microseconds).

## Build and use

Header-only; just add `-I`:

```sh
g++ -O2 -std=c++17 -Wall -Wextra -pthread -Ierdos/lib/include my_tool.cpp -o my_tool
```

```cpp
#include <erdos/bitset_graph.hpp>
#include <erdos/stats.hpp>

int main() {
  erdos::BitsetGraph g = erdos::BitsetGraph::from_edge_list(5, "0-1 1-2 2-3 3-4 4-0");
  erdos::Stats s;
  s.set("edges", g.edge_count());
  s.set("triangles", g.triangle_count());
  s.set("alpha", g.independence_number());
  return g.every_k_set_has_triangle(3) ? 1 : 0;  // C5 has a triangle-free 3-set
}
```

## Tests (exact commands)

C++ (the required flags plus `-Werror`; no warnings):

```sh
cd erdos/lib/tests
make clean all
make test
```

Key output:

```
== test_bitset_graph ==
PASS test_bitset_graph
== test_exact ==
PASS test_exact
== test_parallel ==
PASS test_parallel
== test_stats ==
PASS test_stats
```

Python:

```sh
cd erdos/lib/py
python3 -m unittest -v test_verify_common
```

Key output: `Ran 17 tests in 0.040s` / `OK`.

What the tests cover: C5, K4, K_{2,3}, P4, empty graphs, error controls,
edge-list round trips, brute-force cross checks on deterministic random
graphs (triangle count, clique number, independence number, property P,
K_t-freeness), the #813 E17/E18K6 witnesses plus corrupted variants, 1 vs 4
vs 8 thread determinism, partition coverage, exception propagation, 128-bit
word boundaries in `Bits`, rational normalization/rounding/overflow, and
stable JSON escaping.

## Integration example (#813)

`examples/verify813_witness.cpp` is a **new** file that re-verifies
`813/h18/WITNESSES.txt` with `BitsetGraph`. The original
`813/h18/verify_h18.py` and every other engine are untouched.

```sh
cd erdos/lib
g++ -O2 -std=c++17 -Wall -Wextra -Werror -pthread -Iinclude \
    -o /tmp/verify813_witness examples/verify813_witness.cpp
/tmp/verify813_witness
```

Key output (see `logs/example_813.log`):

```
ok   E17: every 7-set contains a triangle (bad7 == 0)
ok   E17: no K5
ok   E17: no K6
ok   E17: alpha == 3
ok   E18K6: every 7-set contains a triangle (bad7 == 0)
ok   E18K6: contains K5
ok   E18K6: no K6
ok   E18K6: alpha == 3
ok   remove 0-1  bad7=1 K5=0 -> REJECTED
ok   remove 1-8  bad7=25 K5=0 -> REJECTED
ok   remove 12-14  bad7=48 K5=0 -> REJECTED
ok   add 0-7  bad7=0 K5=1 -> REJECTED
...
ALL CHECKS PASSED
```

The bad7 counts 1/25/48 match the ones recorded in
`813/h18/MINI-INFORME.md`, so the example reproduces the known result with
the new library.

## What this does NOT test

* It does not prove any Erdos statement. It recomputes invariants exactly for
  the given finite inputs.
* No search completeness: the example verifies witnesses, it does not search.
* No performance or speedup claims. `parallel.hpp` is about deterministic
  output, not about being faster.
* Exponential routines have no timeout/interrupt support and are practical
  only for small `n`.
* The Python module is not a proof checker; it uses exhaustive methods for
  small graphs.
* No MSVC/Windows support (GCC builtins and `__int128` are required).
* Sanitizer runs were attempted but the ASan runtime is not installed on this
  machine (`libasan.so.8` missing), so they are not part of the verified
  claims. See `logs/sanitizers.log`.
* No benchmarks were run, so no statement is made about the speed of the
  bitset graph versus the existing hand-written loops.

## Duplicates detected and future migration plan

Evidence is in `logs/duplicates.log` (read-only inspection of other
directories; nothing there was modified).

| Duplicate | Evidence | Future replacement | Risk |
|---|---|---|---|
| `993/verify.py` and `993_24/verify.py` | `diff -q` is silent: the files are identical; `prufer_tree`, `ahu_key`, `indep_poly` at the same lines | keep one verifier, import graph helpers from `py/verify_common.py` | low (verifier only) |
| `813/h18/verify_h18.py` `build`/`has_triangle_in`/`alpha` | duplicated logic, imported by `verify_any.py` | `py/verify_common.py` | low; keep `verify_h18.py` as the oracle until the example matches |
| `813/h18/search813_k.c` `hasTriangleIn`/`hasK4In`/`hasEdgeIn`/`hasIndep4` and `search_extend.js` `hasTriangleIn` | same algorithm in C and JS | `bitset_graph.hpp` | high (hot loops): benchmark first against the existing logs |
| `132/window_close/lensc3.c` vs `132/window_prune/lensc_base.c` | identical md5 | one shared source | high (active #132 work, performance) |
| `132/window_prune/lensc5.c` vs `132/window_opt/lensc_ref.c` | identical md5 | one shared source | high |
| the `popcount(cand & adj[v]) < need - 1` clique prune | present in 9 lensc variants | shared header/helper | high |
| `23/verify.c`, `23/tfg.c`, `23/blowup.c` | repeated maxcut/bipartite/isomorphism code | a future graph-algorithms module (not in this P1) | medium |
| `835/src/common.py` `popcount` | hand-written helper | Python `int.bit_count` | low |
| `132/general_growth/scripts/exactlib.py` | local exact-arithmetic helpers | `exact.hpp` for rational parts (it is currently integer geometry) | medium |

Migration rules:

1. Never touch the active #813 work from this library. The example is the
   only integration point, and it is a copy.
2. Migrate one file at a time, using the original verifier's output as the
   oracle, and keep the original until the new path matches exactly.
3. For the C engines (`lensc*`, `search813_k.c`), first consolidate the
   duplicates, then swap in library helpers only with benchmark evidence.
   These are hot loops and `window_opt/logs/` already contains the baselines.
4. Python verifiers should import from `py/verify_common.py` rather than
   re-implement bitmask helpers.

## Logs (real output from this session)

* `preflight.log` -- terminal id, date, writable check, gcc/g++/python versions.
* `header_check.log` -- header line counts.
* `smoke.log` -- first compile/run of all four headers.
* `cpp_build.log` -- C++ build with `-Wall -Wextra -Werror -pthread`.
* `cpp_tests.log` -- C++ test run.
* `python_tests.log` -- unittest run.
* `example_build.log` / `example_813.log` -- #813 example build and output.
* `duplicates.log` -- read-only duplication evidence.
* `sanitizers.log` -- attempted ASan/UBSan run (runtime unavailable).
