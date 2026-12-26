# Erdős #693 — OEIS A391118 max-gap census (extension)

Problem: For k>=2 and large n, A = {a_1<...} integers in [n,n^k] with a divisor in (n,2n). Estimate max_i (a_{i+1}-a_i). OEIS A391118 (k=2 case): a(n)=max gap in [n,n^2].

This package extends the census from the OEIS b-file range (n=3..1000) to n=25,000 with exact computed values.

## Contents
- `code/census.c` / `code/census` — C census program (block-sieved).
- `code/verify.py` — independent Python verifier (sample recomputation + OEIS cross-check).
- `results/a_n.txt` — n a(n) for n=3..25000.
- `results/records.txt` — running maxima (record gaps).
- `results/part1.txt`, `results/part2.txt` — raw process outputs.
- `logs/` — commands, source snapshots, verification output.
- `manifest.sha256` — SHA-256 of all files.

## Method
For fixed n, mark every integer x in [n,n^2] that has a divisor d with n<d<2n (by iterating d and its multiples, block-sieved for cache efficiency). Then scan for the largest difference between consecutive marked values. Single-threaded, `nice -n 10`, <4 GB RAM.

## Verification
`python3 code/verify.py` recomputes an independent Python sample (n<=300 all, plus random n up to 2000) and cross-checks n=3..1000 against the OEIS b-file. See `logs/verify_output.txt`.

## Limitations
- Only k=2 (OEIS A391118). General k not addressed.
- Census is computational; no proof of polylogarithmic bound.
- No files >100 MB; results ~ a few hundred KB.
