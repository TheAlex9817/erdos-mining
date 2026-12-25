# Erdős #271 / OEIS A005487 — Stanley sequence S(0,4) extended to 400,001 terms

## Claim

We extend the greedy Stanley sequence S(0,4) (OEIS A005487, Erdős #271) from our
previously submitted 200,001-term table to **400,001 terms** (indices 0..400,000).
The last term is a(400000) = 3,820,333,005; a(300000) = 3,196,823,860.

Definition: a(0)=0, a(1)=4, and a(k+1) is the least integer > a(k) such that
{a(0),...,a(k),a(k+1)} contains no nonconstant 3-term arithmetic progression.

## Documented frontier (checked 2026-12-25)

- OEIS A005487 b-file: 10,001 terms (https://oeis.org/A005487/b005487.txt).
- wave8p/Sothanaphan (arXiv:2512.11983) used 20,000 terms.
- Our earlier package `erdos/271` (submission on 2026-12-24) gives 200,001 terms.
- Problem: https://www.erdosproblems.com/271

This package adds the exact terms a(200001)..a(400000) (200,000 new terms).

## Method

`code/gen_stanley.c` (gcc -O3 -march=native): O(N^2) bitset forbidden-marking.
When a new term t is accepted, every y = 2t - s (s < t in the sequence) is marked
forbidden (it would complete a 3-AP s, t, y). The next term is the least unmarked
integer above t. Bitset capacity grows as needed (up to 2^34 bits). Run with
`nice -n 10 ./code/gen_stanley 400000 results/terms.txt` (single thread; run took
2475.2 s and produced 400,001 terms; the forbidden bitset grows to 2^33 bits,
about 1 GB, since max term is 3,820,333,005).

## Verification

`code/verify_extension.py` (independent Python implementation):
- prefix 0..200000 matches `erdos/271/results/terms.txt`: 0 mismatches;
- prefix 0..10000 matches a freshly fetched OEIS b005487.txt: 0 mismatches;
- direct set-based greedy regeneration of the first 10,000 terms (completely
  separate implementation): 0 mismatches;
- 35 sampled new terms (indices 200001..400000) checked for 3-APs against all
  400,001 terms: PASS;
- SHA256(le64 a_0..a_400000) = 1b74575fc1d01d459bd426f381287b6fbd891a6e46c696ca86a14926146152ea;
- checkpoints: a(200000)=1333042839, a(200001)=1333051934, a(300000)=3196823860,
  a(399999)=3820327932, a(400000)=3820333005.

`code/verify_stanley.py` (earlier checks, `logs/verify_stanley.log`):
- sorted uniqueness and index contiguity;
- 3-free spot check for first 20,000 terms: PASS;
- greedy completeness up to index 4999 (last=1110974): 0 uncovered;
- checkpoints and hash recorded.

## Limitations

- 3-freeness beyond the sampled new terms is checked only by the generator's marking
  procedure, not by an O(N^2) exhaustive pairwise check on all 400,001 terms.
- Greedy completeness (minimality of each omitted integer) is checked only up to
  index 4999; the full greedy verification up to index 400,000 is not run.
- Asymptotic statements about S(0,4) are not addressed.

## Novelty

Exact terms a(200001)..a(400000) beyond the OEIS b-file (10,001 terms), the
wave8p 20,000-term certificate, and our previous 200,001-term submission.
