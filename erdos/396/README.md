# Erdős Problem #396 — exact census of E_k up to 10^9 (MathMining first-ruby package)

**Status: partial finite computation.** This does not solve Erdős Problem #396.
It gives new exact computational data beyond the documented finite frontier,
with two independent implementations and independent verification.

The problem (https://www.erdosproblems.com/396): for every k, does there exist
n with `n(n-1)...(n-k) | C(2n,n)`? Define
`E_k = {n > k : n(n-1)...(n-k) divides C(2n,n)}`.

## New exact data

Counts at N = 1,000,000,000 (single-threaded exhaustive segmented sieve):

| k | E_k(10^9) | density |
|---:|---:|---:|
| 0 | 123,795,966 | 0.123795966 |
| 1 | 14,291,213 | 0.014291213 |
| 2 | 1,593,838 | 0.001593838 |
| 3 | 171,164 | 0.000171164 |
| 4 | 17,952 | 0.000017952 |
| 5 | 1,883 | 0.000001883 |
| 6 | 188 | 0.000000188 |
| 7 | 20 | 0.000000020 |
| 8 | 2 | 0.000000002 |

- E_0(10^9) reproduces Ford–Konyagin Table 1 exactly.
- E_1..E_3 extend the documented exact E_k counts from 10^8 to 10^9
  (Branch's verified review computed E_0..E_3 to 10^8; E_1 density ~0.0139
  there, our exact count is 1,393,355 at 10^8).
- E_4..E_8 at 10^9 are first exact counts in the sources checked.
- The scan also reproduces OEIS A375077 a(1)..a(8) =
  2, 2480, 8178, 45153, 3648841, 7979090, 101130029, 339949252.
- First non-governor witnesses (a block term m fails m | C(2m,m)) below 10^9:
  k=1: 561; k=2: 40,664; k=3: 1,441,378; k=4: 2,366,563;
  k=5: 9,345,089; k=6: 9,345,089. No non-governor k=7 or k=8 witness
  exists below 10^9. The k=2,3,4 values match Dehorty's repository docs;
  k=1,5,6 and k=7,8 absence are new from this scan.

In `results/records_1e9.tsv`, `none` in the non-governor column means no such
witness in [1,10^9] (k=0 is impossible; k=7,8 absent below 10^9).

No new A375077 term is claimed: the published frontier is
a(16)=20,021,368,432,952,099, and extending it requires scanning at least
2e16 integers (infeasible single-threaded: our code runs at ~4.7e6/s).

## Files

- `body.txt` — MathMining submission body (`claim=partial`).
- `code/census.c` — primary event-sieve census (Kummer carries, small-prime
  digit tables, sqrt(2n) residual screen).
- `code/verify_direct.c` — independent direct-factor-list verifier.
- `code/verify.py` — independent Python checks (SPF+Legendre brute force to
  10^5, published Ford–Konyagin E_0 counts, A375077 witness valuations,
  non-governor checks).
- `code/make_results.py` — builds `results/` tables from the census log.
- `logs/sources.txt` — live-source and frontier audit.
- `logs/census_1e9.log`, `logs/verify_direct_1e9.log`,
  `logs/python_verify.log`, `logs/compile.log` — commands, outputs, timing,
  memory.
- `results/prefix_counts.tsv` — counts at checkpoints 10..10^9.
- `results/counts_1e9.tsv`, `results/records_1e9.tsv` — final counts and
  first-witness/non-governor records.
- `manifest.sha256` — checksums of all package files.

## Verification commands

```sh
# from erdos/396
nice -n 10 /tmp/opencode/396/bin/census 1000000000 8
nice -n 10 /tmp/opencode/396/bin/verify_direct 1000000000
python3 code/verify.py logs/census_1e9.log logs/verify_direct_1e9.log
```

Both C programs are single-threaded, use <80 MB RAM, and write only small
logs/results. Observed single-threaded runs (nice -n 10): census 3m37s (15.6 MB RSS),
verify_direct 8m29s (70.8 MB RSS).

## Limits

Exhaustive only for n <= 10^9 and k <= 8. No claim about k >= 9, n > 10^9,
asymptotic densities, or the open problem itself. Minimality of non-governor
records holds only in [1,10^9]. OEIS a(1)..a(9) were checked for witness
validity; a(10)..a(16) were read and cited, not recomputed. Python brute
force is only to 10^5; the full 10^9 independent check is the separate C
implementation `verify_direct.c`.
