# Erdős #962 — OEIS A327909 extension to n = 2201..2203

Erdős problem #962 asks for the maximal `k` such that some `m <= n` has each of
`m+1, ..., m+k` divisible by a prime `> k`; equivalently, with

`A(k) = min { s >= 1 : every x in [s, s+k-1] has a prime factor > k }` (OEIS A327909),

`k(n) = max { k : A(k) <= n+1 }`.

## Result (honest partial computational extension)

```
A(2201) = A(2202) = A(2203) = 1575356265925
```

This is a small **genuine extension** of the exact table beyond the prior claimed
frontier `n <= 2200`: the three new terms are the continuation of the plateau at
`A(2200) = 1575356265925`. They are **not** a new plateau/run.

The clean single-threaded scan of `[1575356265925, 1669711328709)` (`NMAX=2600`,
420.9 s, 1,101,228,368 smooth events) found no new plateau start and no further
`A(n)` for `n = 2204..2600`. For those n it proves only the lower bounds
`A(n) > 1669711328709 - n` (`results/lower_bounds.txt`). It does not change
`k(10^12) = 1945` or any reported `k(n)` landmark. An earlier interrupted run
reached `1743665296837` with `found=3, maxfound=2203` before the process
supervisor killed it (`logs/main_run_interrupted_progress.txt`); that progress is
consistent but is not the basis of the claim.

Prior live frontier checked on 2026-12-25: the OEIS b-file for A327909 stops at
`n = 1600` (`a(1600) = 344421234376`), while the MathMining/erdosproblemaday
submission `zh7pfa` by backlands420 (2026-12-24, reviewed PARTIAL 2026-12-25)
claims `A(n)` for all `n <= 2200` and `k(10^12) = 1945`. Our package extends the
exact table beyond `n = 2200` by the values listed in
`results/a327909_extension.txt`, computed by a single-threaded segmented
logarithmic sieve and independently re-verified: run certificates by exact trial
division; minimality of `A(2201..2203)=X0` follows from the prior anchor
`A(2200)=X0` plus monotonicity in `k`; the separate floating-point-log gap
verifier is unit-validated on a known plateau and smoke-tested on the first
`10^8` above `X0` at `K=2204`.

`body.txt` ends with `claim=partial`.

## Package layout

- `code/a327909_scan.cpp` — main scanner: single-threaded segmented fixed-point
  (u16, 256 units per bit) log sieve over `[X0, X1)`, streaming every `NMAX`-smooth integer with its largest
  prime factor into an exact monotone step-function/union-find scan that finds
  first gaps of length `>= n` for every `n` in the requested range.
- `code/verify_independent.cpp` — independent lower-gap verifier: single-precision
  log sieve with a small-prime wheel period (`2^5 3^3 5 7`), no gpf array and no
  stack/union-find; directly tracks previous `K`-smooth barrier and confirms no
  run of length `>= K` in an interval.
- `verify.py` — standard-library verifier: live-source snapshots and hashes,
  OEIS/backlands agreement, anchor checks, exact trial-division run
  certificates, boundary smoothness, independent gap-verification log checks,
  file-size checks.
- `logs/` — exact commands, environment, live-source snapshots + SHA-256
  manifest, compile/run logs, independent gap-verification log, verification log.
- `results/` — claimed extension values, summary, main scan raw output.
- `body.txt` — submission text with The claim / What we checked / Not checked /
  Context and trailing `claim=partial`.
- `manifest.sha256` — SHA-256 of every file except itself.

## Reproduction

```sh
cd /home/alexis/Documentos/git/General/erdos/962
g++ -O3 -march=native -std=c++17 -o /tmp/opencode/962/a327909_scan code/a327909_scan.cpp
g++ -O3 -march=native -std=c++17 -o /tmp/opencode/962/verify_independent code/verify_independent.cpp
nice -n 10 /tmp/opencode/962/a327909_scan 1575356265925 2600 420 10000000000000 /tmp/opencode/962/main_run.txt 2201 /tmp/opencode/962/main_prog.txt
# independent gap-verifier unit validation + smoke check (full commands in logs/commands.txt):
nice -n 10 /tmp/opencode/962/verify_independent 24525225 31183251 260
nice -n 10 /tmp/opencode/962/verify_independent 1575356265925 1575456265925 2204
nice -n 10 python3 verify.py
```

Manifest:

```sh
cd /home/alexis/Documentos/git/General/erdos/962 && \
find . -type f ! -name manifest.sha256 | LC_ALL=C sort | xargs sha256sum > manifest.sha256 && \
sha256sum -c manifest.sha256
```

## Limits / non-claims

- Minimality of the *anchor* `A(2200) = 1575356265925` is taken from the prior
  backlands420 computation; it was not re-sieved from 1. We verify its data
  matches the OEIS b-file on `1..1600`, that `X0-1` is 2200-smooth, and the run
  at `X0` by trial division.
- No new plateau/run was found by the clean scan up to `1669711328709`; an
  interrupted run reached `1743665296837` with the same found set, but we do not
  claim a clean scan beyond the former. The main scan stopped at a 420 s time
  cutoff, not because the range was exhausted.
- No proof of `log k(n) <= (log n)^{1/2+o(1)}` or any asymptotic bound; no Lean
  formalization. Finite computation only. Novelty checked only against live
  sources on 2026-12-25.
- Single thread, `nice -n 10`, memory well below 512 MB, scratch in
  `/tmp/opencode/962`, no file above 100 MB.
