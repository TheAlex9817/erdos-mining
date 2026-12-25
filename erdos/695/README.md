# Erdős problem #695 — certified prime-chain endpoints for lengths 24–36 and a conditional lower bound for M_23

## Summary

Let a prime chain be a strictly increasing sequence of primes
`p_1 < p_2 < ... < p_k` with `p_{i+1} ≡ 1 (mod p_i)`, and let `M_h` be the
least prime that can end a prime chain of length `h` (equivalently, the least
prime of Pratt-tree height at least `h`, where `H(2)=1` and
`H(p)=1+max_{q | p-1, q prime} H(q)`).

This package provides:

1. **New certified explicit chain endpoints** (upper bounds for `M_h`) for
   `h = 29..36`, which — in the live sources checked on 2026-12-25 — have no
   smaller published bound except the much larger greedy A061092 terms:

   | h | previous best bound found | certified endpoint in this package | status |
   |---:|---:|---:|---|
   | 23 | 2957807053316399 | 2957807053316399 | unchanged upper bound (A082449 b-file) |
   | 24 | 102340420623911299 | 94649825706124769 | improved (×1.0813) |
   | 25 | 693027787614237463 | 693027787614237463 | unchanged upper bound |
   | 26 | 11989855155001502477 | 4609551154974565799 | improved (×2.6011) |
   | 27 | 167857972170021034679 | 82971920789542184383 | improved (×2.0231) |
   | 28 | 3506325202899107096567 | 829719207895421843827 | improved (×4.2259) |
   | 29 | — | 23895913187388149102323 | new upper bound |
   | 30 | — | 214858204377626924389127 | new upper bound |
   | 31 | — | 5034072378143103410889197 | new upper bound |
   | 32 | — | 57350191649731557845575283 | new upper bound |
   | 33 | — | 2286091294577950475500311563 | new upper bound |
   | 34 | — | 12081773707543448186134072823 | new upper bound |
   | 35 | — | 24163547415086896372268145647 | new upper bound |
   | 36 | — | 1208177370754344818613407282351 | new upper bound |

   Every chain is listed with its successive multipliers in
   `results/best_chains.json`; every prime of every chain has an explicit
   Pocklington certificate. **These are upper bounds only**: the beam search
   in this package is not exhaustive and does not prove minimality.

2. **A conditional, rigorously derived lower bound for `M_23`**:
   assuming the published verified value
   `M_22 = 866284735109723` is the least prime with height ≥22, then
   `M_23 >= 1732569470219619` (details in `results/lower_bound.json` and
   `code/lower_bound.py`). Together with the published upper bound
   `M_23 <= 2957807053316399` from OEIS A082449's b-file, this locates
   `M_23` in `[1732569470219619, 2957807053316399]` conditional on `M_22`
   being exact.

3. **Independent verification** in `independent_verification/verify_chains.py`
   using no code from the primary search: it re-checks all 36 chains, all 630
   Pocklington certificate steps, the strict improvements, the lower-bound
   factorization witnesses, and the saved live snapshots. It ends with
   `INDEPENDENT VERIFICATION PASS` (`logs/independent_verify.log`).

The two asymptotic questions of Erdős problem #695 remain completely open.

## Exact definition and live frontier checked (2026-12-25)

- **Erdős problem #695** (`https://www.erdosproblems.com/695`, last edited
  17 October 2025): for a sequence of primes with
  `p_{i+1} ≡ 1 (mod p_i)`, asks whether
  `lim_k p_k^{1/k} = infinity`, and whether there exists such a sequence with
  `p_k <= exp(k (log k)^{1+o(1)})`. Both remain open.
- **OEIS A061092** (`https://oeis.org/A061092`):
  `a(0)=1; a(n) = smallest prime of the form k*a(n-1)+1`. This is the greedy
  chain, NOT `M_h`. Its b-file has 101 terms `n=0..100`; snapshot SHA-256
  `5cf4aa990b842f2941b3c22bf599def78332f68528bcc4f5a647c04a5b2fc34f`.
  The greedy terms `a(h)` for `h=29..36` are much larger than our endpoints
  (ratios from `1.3e8` at `h=29` to `2.0e11` at `h=36`; see
  `results/records_table.tsv`).
- **OEIS A082449** (`https://oeis.org/A082449`): least prime requiring `n`
  greatest-prime-factor steps to reach 2; its terms are upper bounds for
  `M_{n+1}`. Its b-file has 23 terms `a(0..22)`, ending
  `a(22) = 2957807053316399` (snapshot SHA-256
  `9e99ffb608c23417230cf0fcc098323f11d482496f92f2388b3971f371402a41`).
  Its comment lists upper bounds through `a(27)` (i.e. chain length 28):
  `a(23) <= 115504631269039577`, `a(24) <= 693027787614237463`,
  `a(25) <= 11989855155001502477`,
  `a(26) <= 167857972170021034679`,
  `a(27) <= 3506325202899107096567`.
- **erdosproblems.com/695**: confirms the definition and both open questions;
  page at `results/live/erdosproblems_695_2026-12-25.html`.
- **erdosproblemaday.com/problem/695**: status OPEN; lists three VERIFIED
  partial submissions:
  - `rgj598` (backlands420, 2026-12-23): exact table `M_15..M_21`
    (`377982107, 1432349099, 22111003847, 54560052479, 619108107719,
    7242080052479, 64750853277599`);
  - `waifuq` (David Balsa, 2026-12-23): explicit chains of lengths 13, 14,
    and 21–25; upper bounds including `m(24) <= 102340420623911299` and
    `m(25) <= 693027787614237463`;
  - `qpz92x` (Nicolas Fernando Martini, 2026-12-25): `M_22 =
    866284735109723`, the only prime up to that size ending a chain of
    length 22;
  - the site's own working report (`/report/695`, 2026-07-28) gives exact
    `M_1..M_14` (through `M_14 = 36449279`, exhaustive over the
    2,230,095 primes `<= 36,449,279`) and notes that the greedy chain stops
    minimizing at length 4.
- **MathMining** (`https://mathmining.xyz/`, snapshot SHA-256
  `c37ab0165e5604fc0e4e70a2d23c8e69b6358c331868dff9913878bc6826039d`):
  parsed `const RAW` (1712 rows) and `const NOORIG` (160 keys). Problem 695
  has three rows (`rgj598`, `waifuq`, `qpz92x`), all PARTIAL/VERIFIED and
  **none is in NOORIG**; `thealex9817` has 91 rows total and **no row for
  695** (first-ruby condition holds). Details in
  `results/live_sources.json` and `logs/live_sources.log`.

## Method

`code/search_chains.py`:

1. Seeds the prime pool with the published exact values `M_1..M_22` and the
   best published upper bounds `M_23..M_28`; for each seed number it computes
   its Pratt tree chain by factoring `p-1` and choosing a maximizing prime
   factor.
2. For heights `2..36`, deterministically generates candidates
   `p = k*q + 1` from the 300 smallest known primes at the previous height,
   with even `k <= 500` for odd `q` (all `k <= 500` for `q=2`). Primality
   during the search uses Miller-Rabin (7 deterministic bases below `2^64`,
   16 bases above). The 300 smallest candidates per height are retained.
3. Extracts the best chain at each height and generates a **Pocklington
   primality certificate** for every prime in every chain: `p-1` is fully
   factored as `multiplier * predecessor` (trial division of the small
   multiplier plus inductive primality of the predecessor), and for each
   prime factor `q` of `p-1` a witness `a` satisfying
   `a^(p-1) = 1 (mod p)` and `gcd(a^((p-1)/q)-1, p)=1` is stored.
   Since `p-1 > sqrt(p)`, Pocklington's theorem proves each `p` prime.

Search parameters and timing: `KMAX=500, BEAM=300, HMAX=36`; wall time
56.38 s, peak RSS 14,752 KiB, one thread (`OMP_NUM_THREADS=1` etc.),
`nice -n 10`.

`code/lower_bound.py` proves `M_23 >= 1732569470219619` conditional on
exact `M_22`: any prime `p` with `H(p)>=23` has a prime factor `q | p-1`
with `H(q)>=22`, so `q >= M_22`; the case `q=M_22` forces even multiplier
`k>=4` (as `2M_22+1 = 181*24281*394226227` is composite), giving
`p >= 4M_22+1`; the case `q>M_22` requires the first 42 odd candidates
`M_22+2, ..., M_22+84` to be composite (explicit factorizations saved), so
`q >= M_22+86` and `p >= 2(M_22+86)+1`.

## Independent verification

`independent_verification/verify_chains.py` shares no code with `code/` and
performs:

- exact trial-division factorization of every chain multiplier;
- Pocklington verification for all 630 certificate steps across all 36
  chains (max multiplier 320);
- strict monotonicity of endpoints and comparison against the recorded
  frontier (`M_1..M_22` exact, published bounds for `23..28`);
- comparison of `h=29..36` endpoints against the greedy A061092 b-file;
- recomputation of the conditional `M_23` lower bound and every
  compositeness witness;
- SHA-256 checks of all 11 saved live snapshots and checks of the MathMining
  and OEIS parsed facts.

Run log: `logs/independent_verify.log` — PASS (exit status 0, wall time
0.13 s, peak RSS 17,916 KiB). Result JSON:
`results/independent_verify.json`.

## Limitations (honest partial result)

- The beam search is heuristic, not exhaustive. All endpoints for `h>=24`
  are certified **upper bounds** on `M_h`; no minimality is claimed for them.
- `M_23` is not determined. The lower bound is conditional on the published
  verified exactness of `M_22`; we did not rerun the exhaustive search
  proving `M_22` minimal. The upper bound `2957807053316399` comes from OEIS
  A082449's b-file.
- The asymptotic questions in #695 are untouched.
- No OEIS edit, GitHub issue, or MathMining submission was made.

## Reproduce

From `/home/alexis/Documentos/git/General/erdos/695`:

```sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
       NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
nice -n 10 python3 code/check_live_sources.py
nice -n 10 python3 code/lower_bound.py
nice -n 10 python3 code/search_chains.py
nice -n 10 python3 independent_verification/verify_chains.py
sha256sum -c manifest.sha256
```

`manifest.sha256` was generated from the package root with:

```sh
cd /home/alexis/Documentos/git/General/erdos/695 && \
  find . -type f ! -name manifest.sha256 | LC_ALL=C sort | xargs sha256sum > manifest.sha256
```

## Files

- `README.md` — this report.
- `body.txt` — submission body with the required sections and `claim=partial`.
- `code/chain_tools.py` — primality/factorization/chain/Pocklington tools.
- `code/search_chains.py` — deterministic beam search and certificate builder.
- `code/lower_bound.py` — conditional `M_23` lower bound factors.
- `code/check_live_sources.py` — offline parser of the saved live snapshots.
- `independent_verification/verify_chains.py` — independent exact verifier.
- `results/frontier.json` — published frontier and source map used as seeds.
- `results/best_chains.json` — all 36 chains, multipliers and Pocklington
  certificates.
- `results/records_table.tsv` — frontier comparison and greedy A061092 column.
- `results/search_summary.json`, `results/independent_verify.json`,
  `results/lower_bound.json`, `results/live_sources.json`.
- `results/live/` — saved live HTML/text snapshots from 2026-12-25.
- `logs/` — command log, environment, stdout/stderr and timing/RSS logs.
- `manifest.sha256` — SHA-256 manifest for every file except itself.
