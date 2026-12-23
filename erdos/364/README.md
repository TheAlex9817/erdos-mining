# Erdős #364: exact bounded search for three consecutive powerful numbers

**Question** ([erdosproblems.com/364](https://www.erdosproblems.com/364)).
Are there any triples of consecutive positive integers all of which are
powerful (`m` powerful iff `p | m` implies `p^2 | m`)? Erdős conjectured that
there are none; the conjecture was also made by Mollin and Walsh (1986), and
ABC would imply that only finitely many triples exist.

**Result of this run: EXACT, bounded, PARTIAL.** There is no triple
`n, n+1, n+2` of powerful numbers with `n+2 <= 10^15`. Every powerful number
`m <= 10^15` was generated exactly, in increasing order, and the stream was
scanned for runs of consecutive values; the longest runs have length 2.

| Range | Algorithm | Powerful numbers counted | Stream SHA-256 |
|---|---|---|---|
| 10^7 | Python SPF sieve, definition-level | 6,553 | `8c47cbce2db60e4a8af54487c4a55a3148fa5519f7c44d4071757e296d4d6bd0` |
| 10^10 | C segmented factor-removal sieve, definition-level | 214,122 | `a2b87a2ce3294c8976a361dc31ea7fd66ab6d735f94aebdf5e48bab41e929003` |
| 10^15 | C streaming `a^2 b^3` merge search | 68,575,557 | `c74a316441a502dac530c4a0a04a997d7f679ce932214fd0e16563154221d55d` |

The 10^10 digest is the search's checkpoint at 10^10: the two independent
algorithms produce byte-identical streams where both were run.

Complete pair lists below 10^15: **25 pairs `(n, n+1)`** and **7 pairs
`(n, n+2)`**, matching OEIS A060355 and A076445 exactly (see
`pairs_1e15/`). No `(n, n+2)` pair has a powerful middle, so there is no run of
length 3 anywhere in the range.

## Labels

- **EXACT (bounded)**: the finite statements above; exhaustive enumeration in
  exact integer arithmetic, checked by two independent algorithms in the
  verified range and by factor certificates over the full range.
- **LITERATURE**: the problem is open in general; the sources below.
- **CLAIMED, not verified here**: OpenAI's preprint of 2026-12-14 claims a
  proof of the conjecture; a separate claimed proof of ABC would make
  finiteness unconditional. This run checks neither.

## Prior work

From the erdosproblems.com page and OEIS (accessed 2026-12-23):

- Erdős asked Mahler whether infinitely many pairs of consecutive powerful
  numbers exist; Mahler observed yes via Pell `x^2 = 8y^2 + 1`. Erdős
  believed triples do not exist, with stronger gap conjectures
  ([Er76d], [ErGr80 p.68]).
- Mollin–Walsh, *On powerful numbers*, IJMMS 9 (1986) 801–806.
- Sentance, *Occurrences of consecutive odd powerful numbers*, Amer. Math.
  Monthly 88 (1981) 272–274: Pell families of odd powerful pairs differing by
  2.
- Chan, arXiv:2503.21485 / INTEGERS 25 A7 (2025): no triples `n-1, n, n+1` with
  `n` a cube and `n-1, n+1` both `p^3 x^2`.
- She, arXiv:2507.16828 / INTEGERS 25 A103 (2025): no triples with `n` a cube
  and both neighbours `p^2 x^3`.
- Beckon, *On consecutive triples of powerful numbers*, Rose-Hulman Undergrad.
  Math. J. 20 (2019): a triple's first term must be `7, 27` or `35 mod 36`.
- Aktaş–Murty (2017), fundamental units and consecutive squarefull numbers;
  Stephens–Williams, Math. Comp. 50 (1988) 619–632 (Pell computation,
  `D < 10^8`).
- van Doorn, arXiv:2605.06697 (2026), on three-term progressions of powerful
  numbers, states the consecutive problem as still open.
- OEIS A060355 (consecutive powerful pairs), A076445 (powerful pairs
  differing by 2), A001694 (powerful numbers).
- [erdosproblemaday.com/report/364](https://erdosproblemaday.com/report/364)
  (2026): exact enumeration of pairs differing by 2 proves no *square-centered*
  triple `x^2-1, x^2, x^2+1` for `x <= 10^17` (center `<= 10^34`); the
  unrestricted problem remains open. Our stream at 10^17 reached
  `686,552,743` powerful numbers in an incomplete run, the same count that
  report publishes (see Limits).
- OpenAI, *The Erdős–Mollin–Walsh conjecture and gaps in powerful
  progressions*, preprint 2026-12-14
  ([openai/math](https://github.com/openai/math/tree/main/preprints/The-Erdos-Mollin-Walsh-conjecture-and-gaps-in-powerful-progressions-December-14-2026)):
  claimed proof that no three consecutive positive integers are powerful
  (not refereed, not verified here).

## Method

1. **Unique representation.** Every powerful `m` is uniquely
   `m = a^2 b^3` with `b` squarefree (split each exponent `e >= 2` into
   `e mod 2` for `b` and the rest for `a`). So the powerful numbers are the
   disjoint union of the increasing lists `L_b = {a^2 b^3}` over squarefree
   `b <= floor(N^(1/3))`.
2. **Streaming merge** (`search.c`). A binary min-heap over the 60,794 kernel
   lists at `10^15` emits every value once, in increasing order; no large
   array is ever stored. Exact unsigned 64-bit arithmetic (safe for
   `N <= 10^19`). Invariants enforced: strictly increasing stream, every
   value `<= N`, and emitted total equal to the sum of all list lengths
   (at `10^15` the sum is 68,575,557, equal to the emitted total).
3. **Independent definition-level verifier** (`verify_sieve.c`). A segmented
   sieve that applies the definition directly: for every prime `p <= sqrt(R)`
   it removes `p` from each multiple while counting the exponent and rejects
   exponent 1; any leftover is a prime `> sqrt(R)` with exponent one and is
   rejected too. Different algorithm, different program, shared no code.
4. **Hash protocol** (`hashstream.py`). The canonical stream is the
   concatenation of 8-byte little-endian values; SHA-256 with checkpoints at
   each `10^k`. `hashstream` was cross-checked against `sha256sum` on a dumped
   `10^15` stream.
5. **Certificates** (`certify.py`). Every reported pair member is re-factored
   with deterministic Miller-Rabin (bases valid for `n < 2^64`) and
   Pollard–Brent; the product is checked against the number and every
   exponent must be `>= 2`. For each `(n, n+2)` pair a witness prime `p`
   with `v_p(n+1) = 1` certifies that `n+1` is not powerful.

## Controls

- Definition vs. generation agree for all `n <= 20000` (certify.py) and the
  Python SPF implementation agrees with both C implementations at `10^7`.
- The complete pair lists reproduce OEIS A060355 and A076445 exactly, in
  order, up to each range bound (25 + 7 terms at `10^15`; 14 + 4 at `10^10`).
- Counts match independently published values: `214,122` at `10^10` (also in
  the erdos/366 evidence in this repository) and `686,552,743` at `10^17`
  (erdosproblemaday's square-centered report).
- The C run scanner agrees with a reference Python scanner on the full
  `10^12` stream (`scan_crosscheck_1e12.log`), and the reference scanner is
  itself tested on a planted triple `100,101,102`.
- Negative controls `2,3,6,10,12,18,28,50,99` are rejected by the
  definition; documented pairs `(8,9), (288,289), (12167,12168), (675,676),
  (9800,9801)` certify.
- `hashstream` digest equals `sha256sum` of the raw stream at `10^15`, and the
  same digest was reproduced by two separate search runs.

## Limits and incomplete runs

- The general conjecture is **not** proved here; nothing is claimed above
  `10^15`. A bounded search can never disprove the existence of a triple, and
  no search can prove the conjecture without a uniform argument.
- The erdosproblems.com page mentions `7.38 x 10^28` via OEIS A076445; that
  figure is not a reproducible certificate (A076445 lists known pairs
  differing by 2, largest official term `7.384...x 10^28`) and is not used
  here.
- Two longer runs were started and **stopped early** to stay in budget; their
  logs are kept, with no hashes and no claims:
  - `search_1e19_KILLED_incomplete.log`: main search to `10^19`, killed after
    reaching the `10^18` checkpoint (`count=2,171,766,332`; `10^17`
    checkpoint `count=686,552,743`). Prefix counts are exact; the run did not
    finish, so no complete pair list or digest for `10^19` exists here.
  - `verify_sieve_1e12_KILLED_incomplete.log`: definition-level sieve to
    `10^12`, killed after ~3 hours of CPU with no completed segment output.
- Earlier development checks not saved as logs: the search and the sieve
  agreed byte-for-byte at `10^6` and `10^8` as well.

## Environment

Linux x86-64, 16 cores, 14 GiB RAM; gcc 16.2.1, Python 3.15.2, OpenMP.
Runs on 2026-12-23. The main `10^15` search is single-core (~67 s including
hashing); the `10^10` sieve took 155 s on 16 threads.

## Files

- `body.txt` -- one-paragraph statement of the result.
- `links.txt` -- repository links.
- `search.c` -- exact streaming `a^2 b^3` merge search with run scanner.
- `verify_sieve.c` -- independent definition-level segmented sieve.
- `verify_small.py` -- third implementation (Python SPF, definition-level).
- `hashstream.py` -- SHA-256 checkpoint oracle for the canonical stream.
- `certify.py` -- factor certificates, controls, OEIS cross-checks.
- `scan_crosscheck.py` -- C scanner vs. reference scanner on a full stream.
- `run_all.sh` -- reproduces everything.
- `data/A060355_b.txt`, `data/A076445_b.txt` -- OEIS b-files used above.
- `search_1e15.log`, `hashes_1e15.txt`, `pairs_1e15/` -- main run.
- `verify_sieve_1e10.log`, `hashes_sieve_1e10.txt`, `pairs_sieve_1e10/` --
  independent verifier run.
- `certify_1e15.log` -- certificates (also `pairs_1e15/certificates.txt`).
- `scan_crosscheck_1e12.log`, `verify_small_1e7.log` -- controls.
- `search_1e19_KILLED_incomplete.log`,
  `verify_sieve_1e12_KILLED_incomplete.log` -- incomplete runs, no claims.
- `MANIFEST.sha256` -- hashes of all tracked files.

## How to reproduce

    cd erdos/364
    sh run_all.sh

## AI disclosure

The implementations, searches and report were produced by an AI agent
(SubQ Savant 1.4 Free in OpenCode); the human operator directed the project
and approved this submission.
