# Erdős problem #18: certified lower bound $U(7) \ge 1{,}199{,}998{,}800$

## Claim (finite, computational)

Let $h(m)$ be the largest, over $1 \le s \le m$, of the least number of distinct
divisors of $m$ whose sum is $s$, and let
$U(k) = \max\{m : m \text{ practical},\ h(m) \le k\}$.

We certify exactly:

\[
m = 1{,}199{,}998{,}800 = 2^4 \cdot 3^4 \cdot 5^2 \cdot 7 \cdot 11 \cdot 13 \cdot 37
\quad(\tau(m)=1200,\ \sigma(m)=5{,}938{,}703{,}232)
\]

is practical and

\[
h(1{,}199{,}998{,}800) = 7.
\]

Hence

\[
\boxed{U(7) \ge 1{,}199{,}998{,}800}
\]

improving the previously verified bound $U(7) \ge 994{,}593{,}600$.
The improvement is $205{,}405{,}200$ (20.65%).

Exact data at this $m$ (independent programs agree on every item in bold):

- Every $1 \le s \le m$ is a sum of at most **7** distinct divisors of $m$
  (0 uncovered targets in $[1,m]$).
- Exactly **33,596,524** targets $s \in [1,m]$ require 7 divisors
  (i.e. are not sums of at most 6); the smallest is **835,252,549** and the
  largest is **1,199,998,799** $=m-1$.
- Explicit 7-term witness for the smallest hardest target:
  $835{,}252{,}549 = 599{,}999{,}400 + 199{,}999{,}800 + 34{,}285{,}680 +
  952{,}380 + 15{,}120 + 168 + 1$, all distinct divisors of $m$.
- Exact distribution of the minimum divisor count over $1 \le s \le m$:

| minimum count | targets |
| ---: | ---: |
| 1 | 1,200 |
| 2 | 369,971 |
| 3 | 22,577,177 |
| 4 | 240,656,150 |
| 5 | 543,824,500 |
| 6 | 358,973,278 |
| 7 | 33,596,524 |
| total | 1,199,998,800 |

The count 1,200 is exactly the number of divisors of $m$.

## What we checked

### Frontier checked live (2026-12-25)

Sources fetched and parsed (URLs and parsed records in
`logs/frontier_2026-12-25.txt`):

- `https://mathmining.xyz` — downloaded HTML includes `const RAW` and
  `const NOORIG`. The five problem-18 RAW rows are `apdpx7`
  (backlands420, PARTIAL/VERIFIED, $h(13!)=8$), `q5tpve` (Scott Duke Kominers,
  SOLVED/VERIFIED, marked **NOORIG** in `NOORIG`: "Afina un problema ya
  respondido" — excluded), `7n8dbc` and `ave63u` (Nicolás Iglesias Garcia,
  PARTIAL/VERIFIED: $U(7)\ge994{,}593{,}600$ and $U(6)=1{,}801{,}800$),
  and `efe54z` (itsfinidi, PARTIAL/PARTIAL: $h(1!\dots12!)$ and
  $U(7)\ge122{,}522{,}400$). No row or NOORIG key mentions
  1,199,998,800 or an $h=7$ example above 994,593,600.
- `https://www.erdosproblems.com/18` — statement and references; last edited
  20 December 2026. Recent developments list theoretical claims only.
- `https://oeis.org/A005153` and
  `https://oeis.org/A005153/b005153.txt` — practical numbers; b-file has
  10,000 terms (through 83,984).
- `https://erdosproblemaday.com/problem/18` and
  `https://erdosproblemaday.com/day/18-factorial-divisor-sums-exact-order-log-squared`
  — board, exact values $h(n!)$ through $n=13$, and $U(6),U(7)$ history.
- `https://erdosproblemaday.com/submission/7n8dbc` (verified 2026-12-22),
  `https://erdosproblemaday.com/submission/ave63u` (verified 2026-12-22),
  `https://erdosproblemaday.com/submission/apdpx7` (verified 2026-12-24),
  `https://erdosproblemaday.com/submission/efe54z` (PARTIAL, 2026-12-21).
- Previous champions and code:
  `https://github.com/nicogarrr/erdos-18-practical` (`u7/README.md`,
  `u7/window.cpp`, `u7/cover.cpp`, `u7/byte.cpp`) and
  `https://github.com/backlands420/erdos-18-h-13-factorial` (`e18cert.c`).

The previously verified frontier relevant to this package is
$U(7) \ge 994{,}593{,}600$ (submission `7n8dbc`, verified 2026-12-22) and
$U(6)=1{,}801{,}800$ exact (submission `ave63u`). Our $m$ is strictly larger
than 994,593,600 and is not present in the checked frontier.

### Discovery (candidate enumeration + fast filter)

For any practical $m$ with $h(m)\le7$, $m-1$ is a sum of at most 7 distinct
proper divisors $d_i\mid m$. Setting $q_i=m/d_i$ gives
$1-\sum_i 1/q_i=1/m$ and $\operatorname{lcm}(q_i)=m$. The window enumerator
`code/enumerate_window.cpp` (reciprocal-prefix recursion of the published
method, run in the scratch directory) enumerated all 67,208 necessary
candidates in $[994{,}593{,}601,\ 1{,}200{,}000{,}000]$ in 18.4 s
(`logs/enumerate_window.log`; full candidate list compressed in
`results/candidates_994593601_1200000000.tsv.gz`).

`code/filter_dfs.cpp` applies exact largest-term DFS to a battery of targets
near $m$ and near $m/j$ to reject candidates quickly. It rejected 64,957 and
left 2,251 shallow survivors (`logs/filter_dfs.log`,
`results/survivors_shallow_filter.txt`). The largest survivor,
1,199,998,800, passed the full exact 7-layer bitset check. The shallow filter
is only a discovery aid; the proof of the claim below does not use it.

### Exact compute (layered bitsets)

`code/cover_bitset.cpp` factors $m$, generates all 1,200 divisors, and runs
the 0/1 knapsack in layered bitsets $B_j$ = sums of at most $j$ distinct
divisors, truncated at $m$. It reports zero uncovered targets in $[1,m]$ for
$j=7$ and 33,596,524 uncovered for $j=6$
(`logs/cover_bitset_1199998800.log`; 3.6 s, 1,322,028 KB RSS,
`nice -n 10`, one thread).

Control: the same program on the previous verified champion 994,593,600
reproduces exactly 18,723,516 targets needing 7, first target 690,621,511,
and zero uncovered by 7 (`logs/cover_bitset_control_994593600.log`), matching
the published verification.

### Independent verification (different algorithm and divisor generation)

`code/verify_bytemincount.cpp` implements a byte min-count 0/1 knapsack
(`cost[s] = min(cost[s], cost[s-d]+1)`), generates divisors by a factor-pair
scan instead of factorization, and uses AVX2 only for block minimum updates.
It outputs exactly `h=7`, `first_hardest=835252549`,
`hardest_count=33596524`, `tau=1200`, `unreachable=0`
(`logs/verify_byte_1199998800.log`; 25.4 s, 1,175,592 KB RSS, one thread).

Controls with the same verifier: $h(6)=2$, $h(12)=3$, $h(24)=3$, $h(180)=4$,
$h(7200)=6$; $h(1{,}801{,}800)=6$ with first hardest 1,197,223 and count
112,530 (matching the verified $U(6)$ row); and $h(994{,}593{,}600)=7$ with
first hardest 690,621,511 and count 18,723,516
(`logs/verify_byte_control_*.log`).

The explicit 7-term witness for 835,252,549 was independently re-checked by
the largest-term DFS `e18cert` (`logs/witness_835252549.log`).

## What is new vs. prior work

New: the certified value $h(1{,}199{,}998{,}800)=7$, the improved lower bound
$U(7)\ge1{,}199{,}998{,}800$, the full minimum-count distribution at this $m$,
the exact smallest/largest targets requiring 7, and the explicit witness.
Not new: definitions, the reciprocal-identity candidate method, bitset and
byte DP techniques, $U(6)=1{,}801{,}800$, $U(7)\ge994{,}593{,}600$,
$h(n!)$ through $n=13$, and the theoretical 2026 developments.

## Limitations / not checked

- This is a finite lower bound on $U(7)$ only; $U(7)$ is not determined, and
  no asymptotic question or conjecture in Erdős #18 is resolved.
- The candidate window ended at 1,200,000,000; larger $h\le7$ examples may
  exist. No claim of maximality is made.
- $h(14!)$ was not computed. Random exact DFS sampling of 14! targets near
  the top and across the range found targets requiring 8 but none requiring 9;
  no claim about $h(14!)$ is made here.
- No formalization/Lean proof; results rest on two independent exact
  computations and regression controls.

## Reproduce

```
g++ -O3 -std=c++17 code/cover_bitset.cpp -o cover_bitset
g++ -O3 -std=c++17 -mavx2 code/verify_bytemincount.cpp -o verify_byte
nice -n 10 ./cover_bitset 1199998800 7
nice -n 10 ./verify_byte 1199998800
```

or `bash verify.sh` (compiles both and checks the expected outputs).

`manifest.sha256` lists every packaged file with SHA-256.
