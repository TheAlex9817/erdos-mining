# Erdős #945 / OEIS A048892 — exact census to 31,300,000,000 and minimality of a(15)

## The claim (partial)

Let `tau(m)` be the number of positive divisors of `m`, and let

`a(k) = min { s >= 1 : tau(s), tau(s+1), ..., tau(s+k-1) are pairwise distinct }`

be the least start of `k` consecutive integers with pairwise distinct divisor
counts (OEIS A048892).  The published OEIS b-file
<https://oeis.org/A048892/b048892.txt> (fetched 2026-12-25) has 18 terms and
ends at `a(18) = 239,919,791,836,864`.

**We do not compute `a(19)` or extend the b-file index beyond 18.**  What this
package newly computes, exactly, is:

1. An exhaustive single-threaded segmented `tau` sieve to
   **`N = 31,300,000,000`** which certifies the least-start values
   `a(1)..a(15)`, in particular
   **`a(15) = 31,287,652,672`** (run `31,287,652,672 .. 31,287,652,686`),
   and proves there is no length-16 run up to `N`.  This extends the
   previously verified minimality frontier `a(14)` (verified through
   `2*10^9` in submission `xxk996`) to `a(15)`.
2. The exact step function `F(x)` for every `x <= 31,300,000,000`, the first
   record table `k = 1..15` with tau vectors, and exact counts plus
   first/last starts of length-10..15 windows in `[1, N]`.
3. Independent witness verification of all 18 OEIS terms `a(1)..a(18)` by
   direct prime-trial factorization (different implementation from the C
   sieve), including maximal extension lengths; `a(18)` is a valid 18-run
   whose maximal extension is exactly 18 (it does not extend to 19).

This is a **partial** result: the sequence-index frontier `a(18)` is not
extended, and the polylogarithmic question of Erdős problem #945 remains open.

## Documented frontier and live sources (2026-12-25)

All live checks are recorded with fetch metadata and hashes in
`logs/source_checks.txt`.

- **OEIS A048892** <https://oeis.org/A048892> and b-file
  <https://oeis.org/A048892/b048892.txt>:
  sequence "Start of n consecutive integers with distinct number of divisors".
  The b-file (marked "synthesized from sequence entry") has 18 terms:

  | k | a(k) | | k | a(k) |
  |---:|---:|---|---:|---:|
  | 1 | 1 | | 10 | 95,499 |
  | 2 | 1 | | 11 | 590,890 |
  | 3 | 4 | | 12 | 16,023,339 |
  | 4 | 9 | | 13 | 16,475,964 |
  | 5 | 45 | | 14 | 1,745,175,039 |
  | 6 | 76 | | 15 | 31,287,652,672 |
  | 7 | 270 | | 16 | 347,321,438,520 |
  | 8 | 2,204 | | 17 | 2,620,400,333,120 |
  | 9 | 3,718 | | 18 | 239,919,791,836,864 |

  OEIS credits: more terms from Jud McCranie; `a(15)-a(16)` from Donovan
  Johnson (Feb 17 2010); `a(17)-a(18)` from Martin Ehrenstein (Aug 07 2023).
  Page last modified December 25 2026 (fetched 2026-12-25T20:42:08Z).
- **Problem page** <https://www.erdosproblems.com/945>: statement of
  Erdős–Mirsky (`F(x)` maximal `k` with `n+1,...,n+k <= x` having all `tau`
  distinct; asks whether `F(x) <= (log x)^{O(1)}`).  Last edited
  05 October 2025.
- **Erdős Problem a Day** <https://erdosproblemaday.com/problem/945>: `OPEN`,
  database updated 2025-08-31.  Working report
  <https://erdosproblemaday.com/report/945> (computation date 2026-07-28)
  gives dual exhaustive computation exact through `k = 13` and the full step
  function for `x <= 20,000,000`, with exactly three length-12 windows
  (starts `16023339, 16475964, 16475965`), one length-13 window
  (`16475964`), and no length-14 window.  It explicitly says it did not
  certify `a(14)` minimality.
  Submission <https://erdosproblemaday.com/submission/xxk996>
  (David Balsa, 2026-12-24, `PARTIAL VERIFIED`) claims `F(10^9)=13`,
  `F(2*10^9)=14` (first length-14 at `1,745,175,039`) and a length-15 witness
  at `10,000,000,018,426,211`; the review notes the numbers were already in
  OEIS and the author withdrew novelty.  That length-15 witness is much larger
  than the least start `a(15)=31,287,652,672`.
- **MathMining** <https://mathmining.xyz>, parsed 2026-12-25 from the raw page
  (`const RAW`, `const NOORIG`): 1712 RAW rows, 160 NOORIG entries.  For
  problem 945 the only RAW row is
  `xxk996|945|2026-12-24|David Balsa|PARTIAL|VERIFIED`.
  `xxk996` is **not** in NOORIG, and there is **no** `thealex9817` row for
  problem 945: first-ruby condition holds (problem not NOORIG; no existing
  our ruby).

### Ambiguities

- The OEIS name says "Start of n consecutive integers..." without the word
  "least", but the OEIS terms and the erdosproblemaday report use the
  least-start convention; this package follows that convention.
- The OEIS b-file is synthesized from the sequence entry.  Minimality of
  `a(16)..a(18)` is OEIS-attributed, not independently reproved here.
- "Extend beyond the published b-file frontier" in the sequence-index sense
  (`a(19)`) is **not** achieved.  The extension here is in the
  minimality-certified census frontier (to `a(15)`) and in the exact
  `F(x)`/window-count table (to `31.3 * 10^9`), not in new b-file terms.

## Results

Full machine-readable files are under `results/`:

- `a048892_records.tsv`: `k, start, end, tau_vector` for the first record
  of each run length `k = 1..15`.
- `step_function.tsv`: exact intervals of `F(x)` on `1 <= x <= N`.
- `checkpoints.tsv`: exact run max/start and length-10..15 window counts at
  checkpoints `10^6, 10^7, 2*10^7, 10^8, 10^9, 2*10^9, 10^10, 2*10^10,
  3*10^10, 31.3*10^9`.
- `run_counts.tsv`: counts, first start and last start of length-10..20
  windows within `[1, N]`.
- `oeis_b048892.txt`: fetched OEIS b-file (18 terms).
- `oeis_b048892_witnesses.tsv`: independent factorization of every published
  OEIS term, its full tau vector through maximal extension, and maximal
  extension length.
- `summary.json`: primary run summary.

Record terms certified by exhaustive scan to `N = 31,300,000,000`
(`a(14)` and `a(15)` were already listed in OEIS; the new computation here
is their exhaustive minimality certification to `N`):

| k | a(k) | end a(k)+k-1 |
|---:|---:|---:|
| 1 | 1 | 1 |
| 2 | 1 | 2 |
| 3 | 4 | 6 |
| 4 | 9 | 12 |
| 5 | 45 | 49 |
| 6 | 76 | 81 |
| 7 | 270 | 276 |
| 8 | 2,204 | 2,211 |
| 9 | 3,718 | 3,726 |
| 10 | 95,499 | 95,508 |
| 11 | 590,890 | 590,900 |
| 12 | 16,023,339 | 16,023,350 |
| 13 | 16,475,964 | 16,475,976 |
| **14** | **1,745,175,039** | **1,745,175,052** |
| **15** | **31,287,652,672** | **31,287,652,686** |

`a(1)..a(13)` match the independent erdosproblemaday table exactly.
`a(14)` matches the xxk996 census (`F(2*10^9)=14`, first at
`1,745,175,039`).  The new certified term is `a(15)=31,287,652,672`; no
length-16 run exists up to `N`.  Exact counts of length-k windows inside
`[1, N]` at `N` are:

| k | windows | first start | last start |
|---:|---:|---:|---:|
| 10 | 37,555,008 | 95,499 | 31,299,999,913 |
| 11 | 4,625,575 | 590,890 | 31,299,999,912 |
| 12 | 286,601 | 16,023,339 | 31,299,732,810 |
| 13 | 20,656 | 16,475,964 | 31,297,874,220 |
| 14 | 371 | 1,745,175,039 | 31,287,652,673 |
| 15 | 1 | 31,287,652,672 | 31,287,652,672 |
| 16..20 | 0 | — | — |

In particular, there is a unique length-15 window within `[1, N]`, ending at
`31,287,652,686`; note that the length-14 window starting at `31,287,652,673`
is a subwindow of the length-15 run.

Exact `F(x)` step function (`F(x) = max{k : end_k <= x}` on `x <= N`):

| F | x range |
|---:|---|
| 1 | 1 |
| 2 | 2..5 |
| 3 | 6..11 |
| 4 | 12..48 |
| 5 | 49..80 |
| 6 | 81..275 |
| 7 | 276..2,210 |
| 8 | 2,211..3,725 |
| 9 | 3,726..95,507 |
| 10 | 95,508..590,899 |
| 11 | 590,900..16,023,349 |
| 12 | 16,023,350..16,475,975 |
| 13 | 16,475,976..1,745,175,051 |
| 14 | 1,745,175,052..31,287,652,685 |
| 15 | 31,287,652,686..31,300,000,000 |

## Method

`code/census.c` (C, single thread, `nice -n 10`, elapsed 618.569 s, peak RSS
32,320 KB) uses a segmented multiplicative sieve for `tau`:

- For each segment, initialize `tau(n)` with the 2-adic factor `v_2(n)+1`
  via `__builtin_ctzll`, and a small-prime product accumulator `prod=1`.
- For each odd prime `p <= sqrt(hi)`: multiples of `p` contribute a factor 2
  to `tau` and multiply `prod` by `p`; multiples of `p^k` (`k >= 2`) update
  the factor from `k` to `k+1` and multiply `prod` by `p` again (no division
  in the inner loops).
- After all primes `p <= sqrt(hi)`, if `prod < oddpart(n)` there is exactly
  one residual prime factor `> sqrt(hi)`, doubling `tau`; this also detects
  internal bugs if `prod > oddpart(n)`.
- A streaming last-occurrence scan maintains the longest suffix with
  pairwise distinct `tau` values and records the first start of every new
  record length, counts of length-10..15 windows, and checkpoint snapshots.
- Segments of 131,072 numbers keep the working set in cache; working arrays
  are about 1.3 MB (measured peak RSS 32,320 KB including process overhead).

Command (from the package directory):

```sh
gcc -O3 -march=native -o code/census code/census.c -lm
nice -n 10 taskset -c 0 ./code/census 31300000000 results 131072 \
  > logs/census_stdout.txt 2> logs/census_stderr.txt
```

The measured run summary (elapsed seconds, peak RSS, max run) is in
`logs/census_stdout.txt` and `results/summary.json`.

## Independent verification

`independent/verify.py` (Python standard library) is a separate
implementation and is logged in `logs/verify.log`:

- Direct trial-division factorization with an Eratosthenes prime sieve up to
  `sqrt(max witness)` checks every tau vector in
  `results/a048892_records.tsv` and every published OEIS b-file witness
  `a(1)..a(18)`; it writes `results/oeis_b048892_witnesses.tsv` and verifies
  pairwise distinctness plus maximal extension lengths.  It confirms the
  `a(18)` run has maximal extension exactly 18 (no length-19 extension) and
  that `tau(45..49) = 6,4,2,10,3`.
- A full independent linear smallest-prime-factor sieve recomputes `tau`
  for the entire prefix `1..1,000,000`; its own run scan is compared with
  primary records `k <= 11` and with the `10^6` checkpoint (`max_run=11`,
  start `590,890`, counts 10/11/12/13 = `89/4/0/0`).
- It checks all checkpoints against known values (at `2*10^7`:
  `max_run=13`, start `16,475,964`, counts 12/13/14 = `3/1/0`; at `10^9`:
  `max_run=13`; at `2*10^9`: `max_run=14`, start `1,745,175,039`; at `N`:
  `max_run=15`, start `31,287,652,672`), step-function contiguity, summary
  and `run_counts` consistency, and negative controls (a duplicate tau
  vector and a perturbed start are rejected).
- **Limit:** the verifier does not run a second full scan to
  `31,300,000,000`.  The exhaustive "no earlier a(15)" claim rests on the
  single C implementation; independent checking covers the prefix to `10^6`,
  every witness/record vector, checkpoints, and internal consistency.

## Limitations

- `a(19)` is not computed; the b-file frontier `a(18)` is not extended in
  sequence index/value.
- Minimality of `a(16), a(17), a(18)` is not exhaustively verified here
  (only witness distinctness/maximal extension).  That would require scans
  to about `3.47*10^11`, `2.62*10^12`, and `2.40*10^14`.
- No second full-range independent scan; no formal Lean proof; no asymptotic
  bound on `F(x)`; no human refereeing.  The polylogarithmic question remains
  open.
- Timing is from a shared busy machine (single core, `nice -n 10`).

## Package layout and reproduction

```
945/
  README.md
  body.txt                          # The claim / What we checked / Not checked / Context / claim=partial
  code/census.c, code/census        # primary C segmented sieve (compiled binary included)
  independent/verify.py             # independent verifier (different implementation)
  logs/commands.txt                 # commands and observed results
  logs/source_checks.txt            # live source URLs, dates, hashes, parsed facts
  logs/environment.txt
  logs/census_stdout.txt, census_stderr.txt
  logs/verify.log
  results/a048892_records.tsv
  results/step_function.tsv
  results/checkpoints.tsv
  results/run_counts.tsv
  results/oeis_b048892.txt
  results/oeis_b048892_witnesses.tsv
  results/summary.json
  manifest.sha256
```

Reproduce:

```sh
cd /home/alexis/Documentos/git/General/erdos/945
gcc -O3 -march=native -o code/census code/census.c -lm
nice -n 10 taskset -c 0 ./code/census 31300000000 results 131072 \
  > logs/census_stdout.txt 2> logs/census_stderr.txt
python3 independent/verify.py | tee logs/verify.log
find . -type f ! -name manifest.sha256 | LC_ALL=C sort | xargs sha256sum > manifest.sha256
sha256sum -c manifest.sha256
```
