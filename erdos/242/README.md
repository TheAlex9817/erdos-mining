# Erdős problem #242 (Erdős–Straus conjecture) — PARTIAL computational result

**Status: PARTIAL. This does not prove the conjecture.** It certifies the
statement on a finite initial range (up to 10^8) with an explicit,
independently checkable certificate, and records exact structural data.
The literature already reaches far larger bounds (10^17: Salez 2014;
10^18 reported: Mihnea–Dumitru 2025; an independent 10^18 submission was
posted on erdosproblemaday.com on 2026-12-23). **No improvement of the
bound, and no novelty of the bound, is claimed here.**

The problem (https://www.erdosproblems.com/242): for every integer n > 2
there exist distinct integers 1 ≤ x < y < z such that

    4/n = 1/x + 1/y + 1/z.

## What is verified here

1. **Range certificate.** For every integer n with 2 < n ≤ 10^8 there
   exist distinct positive integers x < y < z with 4/n = 1/x + 1/y + 1/z.
   The evidence is a 7.2 MB certificate of 719,781 exact witnesses for the
   primes p ≡ 1 (mod 24), plus a proved reduction lemma, plus an
   independent Python verifier that regenerates the primes, checks every
   witness exactly, and checks the reduction. Section "Method" below.

2. **Exact solution counts.** For every n ≤ 2000, the exact number
   f(n) = #{(x,y,z) : 0 < x < y < z, 4/n = 1/x+1/y+1/z} and the
   lexicographically first solution are computed (data/counts_242.txt).
   All 1000 published terms of OEIS A073101 match exactly, and an
   independent brute-force re-count matches for n ≤ 300.

3. **Exact structural checks** (logs/structural_checks.log):
   - the reduction precondition holds for every 2 < n ≤ 10^7;
   - the six Mordell residues {1,121,169,289,361,529} mod 840 are exactly
     the CRT combination of the cited filter sets S_5, S_7 (the filters
     themselves are cited from the literature, only the CRT arithmetic is
     checked here);
   - **negative control**: n = 1 and n = 2 (outside n > 2) have *no*
     solution in distinct integers under the same exhaustive exact search,
     while n = 3 has one, (1,4,12);
   - deterministic reproducibility: a second run produces a
     byte-identical certificate (cmp, see below).

## Method

### Reduction lemma (proved here, checked by the verifier)

**Lemma 1 (scaling).** If 4/m = 1/x + 1/y + 1/z with x<y<z then
4/(km) = 1/(kx) + 1/(ky) + 1/(kz) for every k ≥ 1.

**Lemma 2 (three identities).** For t ≥ 1, with the indicated exceptions:

    4/(3t-1) = 1/t     + 1/(3t-1)     + 1/(t(3t-1))        (n ≡ 2 mod 3, n = 3t-1 > 2)
    4/(4t-1) = 1/(t+1) + 1/(t(t+1))   + 1/(t(4t-1))        (n ≡ 3 mod 4, t ≥ 2)
    4/(8t-3) = 1/(2t)  + 1/(t(8t-3))  + 1/(2t(8t-3))       (n ≡ 5 mod 8, t ≥ 1)

with n = 3 handled by (1,4,12) and n = 2 outside the problem. Each is an
algebraic identity (e.g. the first: (n + t + 1)/(tn) = 4t/(tn) = 4/n,
n = 3t-1) and each triple is strictly ordered (e.g. t < 3t-1 < t(3t-1)
for t ≥ 2). verify242.py checks them exactly for t ≤ 200,000.

**Lemma 3 (reduction to p ≡ 1 mod 24).** For every n > 2 either 4 | n,
with the explicit solution (n/2, 3n/4, 3n/2), or n has an odd prime
factor p. For an odd prime p every class mod 24 except p ≡ 1 is covered
by Lemma 2 (p mod 24 ∈ {5,7,11,13,17,19,23}: p ≡ 2 mod 3 covers
5,11,17,23; p ≡ 3 mod 4 covers 7,11,19,23; p ≡ 5 mod 8 covers 5,13).
By Lemma 1 it therefore suffices to verify 4/p for **primes p ≡ 1 mod 24**.

### Search for one prime

For prime p and x with p/4 < x < 3p/4 put a = 4x - p, b = p x. Then

    1/y + 1/z = a/b  ⇔  (a y - b)(a z - b) = b^2 .

Since p is prime and x < p, gcd(a,b) = 1, so each divisor of
b^2 = p^2 x^2 is d = e p^j with e | x^2 and j ∈ {0,1,2}. For every such d
the program tests d < b, a | (b+d), y = (b+d)/a > x and
z = (b + b^2/d)/a > y. Divisors e of x^2 are generated from the prime
factorisation of x (the sieve's prime list is enough since x < N). The
smallest x is recorded, as delta = x - floor(p/4) - 1 and y; z is not
stored but recomputed by the verifier.

Every accepted witness is re-checked inside the searcher with 128-bit
arithmetic: 4xyz = p(xy + yz + zx) and x < y < z.

### Certificate format

`cert/cert242_1e8.bin`: three ASCII header lines

    ES242CERT v1
    N 100000000
    COUNT 719781

followed by COUNT little-endian records of 10 bytes: u16 delta, u64 y.
Prime p is implicit: the verifier regenerates the primes p ≡ 1 (mod 24)
in increasing order and pairs them with the records in order. Any
misalignment or corruption fails the exact witness check.

## Exact commands (from erdos/242/)

    gcc -O2 -march=native -std=c11 -Wall -Wextra -o /tmp/search242 code/search242.c
    gcc -O2 -march=native -std=c11 -Wall -Wextra -o /tmp/count242 code/count242.c

    /tmp/search242 --N 100000000 --cert cert/cert242_1e8.bin \
        --stats data/search_stats_1e8.txt \
        --triples data/triples_1e6.txt --triples-max-p 1000000

    python3 code/verify242.py --self-test
    python3 code/verify242.py --cert cert/cert242_1e8.bin \
        --direct 1000000 --identity-limit 200000 --brute 300

    /tmp/count242 --N 2000 --out data/counts_242.txt
    python3 code/verify242.py --cert cert/cert242_1e8.bin \
        --direct 1000 --identity-limit 1000 --brute 300 \
        --counts data/counts_242.txt --oeis data/b073101.txt

    python3 code/structural_checks.py --limit 10000000

Environment: gcc 16.2.1, Python 3.15.2, Linux x86-64, 16 cores, 14 GiB RAM.
Searcher runtime 26 s wall / 7.9 s CPU; verifier 1 min 58 s.

## Observed results

Search over p ≡ 1 (mod 24) ≤ 10^8 (data/search_stats_1e8.txt):

| quantity | value |
|---|---|
| primes p ≡ 1 (mod 24) verified | 719,781 |
| x values tried in total | 1,102,393 |
| max delta = x - floor(p/4) - 1 | 26 (at p = 8,803,369) |
| max y | 833,328,708,339,754 |
| max z | 416,653,641,819,352,079,499,679,231,510 (at p = 99,999,217) |
| delta histogram (head) | 0:430409 1:235146 2:35358 3:7618 4:6125 5:3383 6:589 7:811 8:98 ... 26:1 |

Verification (logs/verify_1e8.log): 719,781/719,781 primes regenerated
independently, one record each, all witnesses exact (max z identical to
the searcher's), 599,999 identity instances, 7,007 scaled witnesses,
every n in [3, 10^6] reconstructed and checked directly. Counts log
(logs/verify_counts.log): all 1000 A073101 terms match; brute force
matches counts and first solutions for n ≤ 300.

Hashes (data/SHA256SUMS.txt):

    dcd9d89d0c75c30fe9009bf307929efcce78d7942fc48494d026ac1780550fe6  cert/cert242_1e8.bin
    237a1e889b6cecc38dfc8d086a1616b542c01ce489570a11973522bc0eeab4fc  data/triples_1e6.txt
    319a753fb8b21ae3c21d4d1230f0124a173e40745499f7637d1f9b6ac064bbd1  data/counts_242.txt
    cb10dc5c3e9e95520d2789f4044e0f10f3137b79b61b67a5d3fbc90aa0a7f796  data/search_stats_1e8.txt
    c663adb30413b5fa60dd657462ef6deb72ed9c349e31e9d3a4cfbc889bb33a9f  data/b073101.txt

A rerun of the searcher produced a byte-identical certificate (`cmp`).

## Verification: what is and is not checked

Checked: certificate completeness (independent prime sieve + deterministic
Miller–Rabin with bases 2,3,5,7, deterministic below 3,215,031,751), every
stored witness exactly (equation and order), the three parametric
identities on a range (with the algebra in this README covering all t),
scaling, direct reconstruction for every n ≤ 10^6, solution counts against
OEIS for n ≤ 1000 and against a second algorithm for n ≤ 300, and the
negative/positive controls (`--self-test`: a valid witness is accepted, four
planted corruptions are rejected, then the control is restored).

Not checked / not claimed: the full conjecture; any bound beyond 10^8; the
Salez/Mihnea–Dumitru sieve computations; the filter facts S_5, S_7 cited
for context; optimality or minimality of the stored witnesses beyond "first
x found by increasing x".

## Limitations

- The bound 10^8 is about ten orders of magnitude below the published
  10^17/10^18 verifications. This is an independent, self-contained
  reproduction at a modest scale, not a record.
- The range statement is computational: it rests on the certificate and
  the verifier, not on a proof of the conjecture.
- The direct all-n reconstruction is checked to 10^6; beyond that the
  coverage of every n uses the reduction lemma (proved and range-checked).
- One machine, one implementation of the searcher; independence of the
  verifier is by different language and different code, not by a different
  author.

## Submission attempt (single attempt, 2026-12-23)

One POST to https://erdosproblemaday.com/submit (problem 242, claim
`partial`, link to this directory, body.txt, tools disclosure, name
thealex9817, consent) returned **HTTP 400** with the message

    That's five in an hour from one place — give it a rest and try again later.

No slug was issued and no retry was made (one attempt only). The exact
response is saved as response.html with response_headers.txt.

## Prior work (details in prior_work/242.md and links.txt)

- Erdős/Straus/Obláth (1948–1950), Mordell (1969): p ≡ {1,121,169,289,361,529} mod 840 are the hard classes; Terzi (1971) 198 classes mod 120120; Vaughan (1970) count bound; Elsholtz–Tao (2013); Elsholtz–Planitzer (2020); Bright–Loughran (2020); Pomerance–Weingartner (2025).
- Computational bounds: Swett 1999 (10^14), Salez 2014 (10^17), Mihnea–Dumitru 2025 (10^18 reported), PedroFR91 same-day erdosproblemaday.com submission (10^18, independent).
- OEIS: A073101, A075245–A075248, A287116.

## Files

    README.md                 this file
    body.txt                  submission text
    links.txt                 sources and references
    code/search242.c          searcher / certificate builder (C)
    code/count242.c           exact solution counts (C)
    code/verify242.py         independent verifier + self-test (Python)
    code/structural_checks.py structural exact checks (Python)
    cert/cert242_1e8.bin      certificate for all p ≡ 1 (mod 24) ≤ 10^8
    data/search_stats_1e8.txt searcher statistics
    data/triples_1e6.txt      full triples for p ≡ 1 (mod 24) ≤ 10^6
    data/counts_242.txt       exact counts and first solutions, n ≤ 2000
    data/b073101.txt          OEIS A073101 b-file (reference data)
    data/SHA256SUMS.txt       hashes of the data files
    logs/verify_1e8.log       verifier output
    logs/verify_counts.log    counts/OEIS/brute-force output
    logs/structural_checks.log
    prior_work/242.json        saved structured prior-work search
    prior_work/242.md          search table + reading + verdict
