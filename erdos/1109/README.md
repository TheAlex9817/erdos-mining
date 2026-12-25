# Erdős Problem #1109 — explicit squarefree-sumset sets for k = 101..261

This package gives explicit finite sets for Erdős Problem #1109. It is a
computational partial result only: it says nothing about the asymptotic growth
of `f(N)` and does not claim optimality of any bound.

## Definitions used

`f(N)` is the largest size of `A ⊆ {1,...,N}` such that every `a+b` with
`a,b ∈ A` (including `a=b`, i.e. every diagonal `2a`) is squarefree. Write
`a(k)=min{N : f(N) ≥ k}`. A set `A` of size `k` with maximum `M` and all
pairwise sums `a+b` (`a ≤ b`) squarefree proves `f(M) ≥ k`, equivalently
`a(k) ≤ M`.

## Results

The table `results/table.tsv` and sets `results/set_<k>.txt` cover every
integer `k = 101,...,261` (161 sets), all verified below.

Compared with the public `rolottr/erdos-1109-squarefree-records` table for
`k = 101,...,255` (the table cited in the 2026-12-25 `qtekna` submission
review):

- **55 strict improvements** for `k = 101,...,255` (list below),
- **6 new entries** beyond that table: `k = 256,...,261`,
- **100 entries** with the same `M(k)` as the public table (reproduced prior
  witnesses, not claimed as new),
- total reduction over the 55 improved entries: **234,518** in `M`;
  largest reduction: **18,522** at `k = 171` (`49645 -> 31307`).

Strictly improved/new `k:M(k)` values:

```
101:7971 102:8015 103:8243 105:8431 107:8807 108:9035 109:9043
116:10079 117:10111 118:10979 119:11167 120:11523 121:11599 122:11911
123:11991 124:12211 125:13971 126:14331 127:14371 128:14551 129:15051
130:16559 131:17015 132:17179 133:17299 134:17483 135:17647 136:17931
137:18147 138:18563 139:18743 140:18943 141:19263 142:19459 143:19731
144:19911 146:21099 153:22415
170:31307 171:31699 172:32167 173:32995 174:35515 175:36523 176:37819
177:38107 178:40699 179:47923 180:48423 181:48947 182:49219 183:49899
184:51559 185:51739 186:54739
256:101165 257:109945 258:118221 259:125065 260:140969 261:143321
```

Full `M(k)` values and provenance are in `results/table.tsv`; machine-readable
summary in `results/summary.json`.

## Independent verification

```
python3 verify.py
```

The verifier is independent of the search code. It checks every set's
structure (strictly increasing positive integers, size, maximum), and checks
**every** unordered pair `a ≤ b`, including diagonals, by two independent exact
methods: (A) a table of multiples of prime squares up to `2*max(M)`, and
(B) direct trial division by `p^2` for primes `p ≤ sqrt(a+b)`. It also rejects
six planted-fault negative controls and accepts a small positive control
`[1,5]` (confirming that 1 is allowed by the literal definition).

Measured locally (single-thread, `nice -n 10`):

- 161 sets, **2,825,711** unordered sums including diagonals;
- wall time **9.02 s**, user time 8.91 s, maximum RSS **11,512 KB**;
- output: `logs/verify_output.txt`, timing: `logs/verify_timing.txt`.

The verifier exits 0 and prints `VERDICT: ALL_CHECKS_PASSED`.

## Package layout

- `verify.py` — independent exhaustive verifier and negative controls.
- `results/set_101.txt` ... `results/set_261.txt` — sorted explicit sets.
- `results/table.tsv` — `k`, `M`, status, prior `M`, gain, source/set origin.
- `results/prior_frontier_rolottr_101_255.tsv` — prior public table used
  for comparison (URL below).
- `results/summary.json` — counts, highlights, gain totals.
- `code/search_clique.cpp` — C++17 single-thread local-search engine used for
  the local-search sets (one-for-one swaps minimizing non-edges in a k-set).
- `code/build_extensions.py` — deterministic common-neighbor extension step
  (exact bitset maximum clique on small common-neighbor graphs).
- `code/prior_rolottr_witnesses.json` — public rolottr witness JSON (MIT,
  copied for provenance/reproduction; URL in `body.txt`).
- `logs/` — real fetch, build, search-example and verification outputs/timings.
- `body.txt` — claim / what was checked / what was not checked / context.

## Method summary

For sets of size at least 2, every element must be odd and squarefree (because
`2a` is squarefree) and all elements lie in one class modulo 4 (otherwise two
elements have sum divisible by 4). Thus valid sets are cliques in the graph on
eligible integers `a ≤ N` in one class modulo 4, with an edge when `a+b` is
squarefree (`a+b` automatically checks diagonals when `a=b`).

1. **Common-neighbor extensions:** for each public witness `W1..W11`, find all
   common neighbors above its maximum up to fixed caps, then find an exact
   maximum clique in the small induced common-neighbor graph. This produces
   the extension-based improvements (`k = 116..132`, `170..186`) and the new
   `k = 256..261` entries.
2. **Local search:** for selected `k`, start from the best available valid
   set (filtered to the target maximum) and run a single-thread simulated-
   annealing/local-swap search on the conflict graph, then take prefixes of
   any larger valid set found. This produces the `local_search` rows,
   including the improvements in `k = 101..144`, `146`, `153`.
3. **Merge and export:** take the minimum maximum over all valid candidate
   sets and all their prefixes. The final proof for every entry is the
   explicit set in `results/` checked by `verify.py`.

All search runs used at most two single-thread processes concurrently (one in
the reported example), `nice -n 10`, and per-run wall-clock caps of 5–15 seconds;
peak RSS for the recorded search example was about 5 MB. The search is
heuristic, not an exhaustive search.

## Limitations

- These are explicit lower bounds on `f(M(k))` / upper bounds on `a(k)`, not
  exact values, except where explicitly citing prior verified work.
- No optimality or minimality is claimed for any `M(k)`; local search is
  heuristic and could miss smaller sets.
- No asymptotic statement about Erdős Problem #1109 is made.
- The 100 entries whose `M(k)` equals the public role table reproduce prior
  witnesses/prefixes and are not claimed as new.
- Only the web pages and public repository listed in `body.txt` were searched
  for the novelty comparison; this is not a priority proof.
