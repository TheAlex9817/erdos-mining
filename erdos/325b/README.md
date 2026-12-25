# Erdős #325 — cumulative counts f_{k,3}(X) extended to 10^9

## Claim (partial)

Exact cumulative counts

  f_{k,3}(X) = #{ n <= X : n = a^k + b^k + c^k, 0 <= a,b,c integers }

for k = 3, 4, 5 up to X = 10^9, by exhaustive enumeration of unordered triples
0 <= a <= b <= c with a^k+b^k+c^k <= X, marking a bitset of size X+1, then
counting set bits. Counts include n = 0 (0 = 0^k+0^k+0^k); for positive n only,
subtract 1. New exact values beyond the published OEIS b-files (which end near 8.5e4
for k=3): f_{3,3}(10^9) = 100735176, f_{4,3}(10^9) = 771754, f_{5,3}(10^9) = 38945.
Checkpoints at 2*10^8 and 5*10^8 are also reported.

## Exact definition / convention

Nonnegative kth powers, repetition and order allowed, zero allowed (a,b,c >= 0).
This matches OEIS A004825 for k=3 ("sum of at most 3 positive cubes" =
"sum of 3 nonnegative cubes", Mathar). The problem page text cites A003325, but that
sequence is "sum of 2 positive cubes"; its b-file does not match f_{3,3}. We document
this honestly. See sources below.

## Freshly checked sources (2026-12-25/26)

- Problem page: https://www.erdosproblems.com/325 — definition of f_{k,3}(x); recent
  development: resolution of Hypothesis K* (hexagonmath.org/2612.01182v1) implies
  f_{k,3}(x) >= x^{3/k - o(1)} for all k >= 3.
- OEIS A004825 (k=3 sums): https://oeis.org/A004825 — b-file 10000 terms, last
  85401 (https://oeis.org/A004825/b004825.txt). No published frontier beyond 10^5.
- OEIS A003325 (sum of 2 cubes, cited on problem page): https://oeis.org/A003325
  — b-file 20000 terms, last 9763507; does not match f_{3,3}.
- OEIS A051343 (number of representations): https://oeis.org/A051343.
- Deshouillers/Hennecart/Landreau density conjecture (referenced in A004825 comments):
  density ~ 0.0999425.

No published exact cumulative counts beyond 10^8 were found on these pages; our 10^9
values are new computational census data.

## Method

- C++ (code/enumerate.cpp), compiled -O2, single thread, nice 10, <= 2 threads,
  < 4 GB RAM.
- Enumerate a <= b <= c; break inner loops when sum exceeds X; bitset vector<char>
  of size X+1 (~1 GB at X=10^9).
- Count set bits; checkpoints at powers of 10 plus 2*10^8 and 5*10^8 by single pass.
- Max gap and new record gaps computed by a second scan of the bitset.
- Independent second implementation: code/verify_independent.py uses Python sets with a
  different loop structure; counts match at X=10^8 for k=3,4,5 (0 mismatches).

## Exact results

See results/counts_k3.txt, counts_k4.txt, counts_k5.txt.

k=3: f_{3,3}(10^9) = 100735176 (density ~0.1007, consistent with Deshouillers et al.
conjectured density ~0.0999425). Checkpoints: f(2*10^8)=20268438, f(5*10^8)=50481523.
k=4: f_{4,3}(10^9) = 771754. Checkpoints: f(2*10^8)=233122, f(5*10^8)=461076.
k=5: f_{5,3}(10^9) = 38945. Checkpoints: f(2*10^8)=15180, f(5*10^8)=25845.

Gap/record statistics for k=3 up to 10^9: max gap 159 (results/gaps_k3.txt);
new record gap 179851113..179851272 (159). Representation sample verification:
code/verify_sample.py (60 samples, 0 failures).

## Reproduction

```
g++ -O2 -std=c++17 -o code/enumerate code/enumerate.cpp
nice -n 10 ./code/enumerate 3 1000000000
```

No absolute paths in code. Manifest: manifest.sha256.

## Verification

- Prefix X <= 10^8 matches the existing package 325 exactly (0 mismatches) for
  k=3,4,5.
- OEIS small terms: first 20 k=3 sums match A004825 b-file exactly (0 mismatches).
- Independent Python set implementation matches C++ counts at X=10^8 (0 mismatches).
- Sample representations verified by exact integer power sums (0 failures).

## Limitations

- Enumeration counts distinct sums; representation multiplicity not reported at 10^9.
- No proof of conjectured density; computational census only.
- Hypothesis K* resolution cited on the problem page is not verified here.
- Memory ~1 GB at X=10^9; higher X would need more memory/time.

## Novelty / Context

This contributes new exact cumulative counts f_{k,3}(10^j) for k=3,4,5 up to 10^9,
including checkpoints at 2*10^8 and 5*10^8, beyond the published OEIS b-files
(A004825 has 10000 terms, last 85401). The values f_{3,3}(10^9)=100735176 and
corresponding k=4,5 counts are not in the cited b-files.
