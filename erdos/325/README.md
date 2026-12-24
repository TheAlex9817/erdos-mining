# Erdős #325 — cumulative counts f_{k,3}(x)

## Claim

For k=3,4,5 we compute the exact cumulative counts

  f_{k,3}(X) = #{ n <= X : n = a^k + b^k + c^k for integers 0 <= a,b,c }

by exhaustive enumeration of unordered triples 0 <= a <= b <= c with a^k+b^k+c^k <= X,
marking a bitset of size X+1, then counting set bits. Results up to X=10^8 are given in
results/counts_k*.txt. Counts include n=0 (0=0^k+0^k+0^k), matching OEIS A004825; for positive n only, subtract 1.

## Exact definition / convention

Nonnegative kth powers, repetition and order allowed, zero allowed (a,b,c >= 0).
This corresponds to OEIS A004825 for k=3 ("sum of at most 3 positive cubes" =
"sum of 3 nonnegative cubes", Mathar). The problem page text cites A003325, but that
sequence is "sum of 2 positive cubes"; its b-file (20000 terms, last 9763507) does not
match f_{3,3}. We document this honestly. See sources below.

## Method

- C++ (code/enumerate.cpp), compiled -O2, single thread, nice 10.
- Enumerate a<=b<=c; break inner loops when sum exceeds X; bitset vector<char> of size X+1.
- Count set bits; checkpoints at powers of 10 by single pass.
- Independent second implementation: code/verify_independent.py uses Python sets with a
  different loop structure; counts match at X=10^6 for k=3,4,5 (and all checkpoints).
- Positive control: generated sorted sums for k=3 reproduce all 10000 terms of OEIS
  A004825 b-file (included as results/b004825.txt) exactly (0 mismatches), last 85401.
  See code/positive_control.sh.

## Exact results

See results/counts_k3.txt, counts_k4.txt, counts_k5.txt.

k=3: f_{3,3}(10^8) = 10172775 (~10.17% density, consistent with Deshouillers et al.
conjectured density ~0.0999425).
k=4: f_{4,3}(10^8) = 139393.
k=5: f_{5,3}(10^8) = 10148 (all sums distinct, no collisions).

Gap/record statistics for k=3 up to 1e8: max gap 150 (results/gaps_k3.txt).
Representation multiplicity distribution up to 1e6: results/reps_k3_1e6.txt.

## Reproduction

```
cd erdos/325
g++ -O2 -o code/enumerate code/enumerate.cpp
nice -n 10 ./code/enumerate 3 100000000
```
No absolute paths in code. Manifest: manifest.sha256.

## Novelty / Context

This contributes new exact cumulative counts f_{k,3}(10^j) for k=3,4,5 up to 10^8,
beyond the published OEIS b-files (A004825 has 10000 terms, last 85401). The values
f_{3,3}(10^7)=1037873, f_{3,3}(10^8)=10172775, and corresponding k=4,5 counts are
not in the cited b-files. Sources:
- Problem page: https://www.erdosproblems.com/325
- OEIS A004825 (k=3 sums): https://oeis.org/A004825 (b-file https://oeis.org/A004825/b004825.txt)
- OEIS A003325 (sum of 2 cubes, cited on problem page): https://oeis.org/A003325
- OEIS A051343 (number of representations): https://oeis.org/A051343
- Deshouillers/Hennecart/Landreau density conjecture (referenced in A004825 comments).

## Limitations

- Only up to 10^8; higher X not attempted due to time/memory budget.
- Enumeration counts distinct sums; representation multiplicity only reported up to 1e6.
- No proof of conjectured density; computational census only.
- The 2026 Hypothesis K* resolution cited on the problem page is not verified here.
EOF
echo done