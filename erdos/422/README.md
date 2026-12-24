# Erdős #422 — Hofstadter Q-sequence (A005185): exact prefix statistics

## Claim

For the Hofstadter Q-sequence defined by Q(1)=Q(2)=1 and
Q(n)=Q(n-Q(n-1))+Q(n-Q(n-2)) for n>=3, we computed exact prefix
statistics up to N=10^9 terms:

- The recurrence is well-defined (indices in [1,n]) for all 1<=n<=10^9; no "death".
- max Q(n) for n<=10^9: 530,520,696.
- distinct values attained among Q(1..10^9): 43,497,538.
- missing integers in [1,max]: 95,545,314.
- missing integers in [1,N]: 565,024,618 (dominated by values > max, not "globally missed").

Checkpoints (N, max Q(N-prefix), distinct attained):

| N | max Q | distinct attained |
|---|---|---|
| 10^7 | 5,283,114 | 4,354,629 |
| 10^8 | 52,858,315 | 43,435,912 |
| 10^9 | 530,520,696 | 43,497,538 |

Intermediate checkpoints every 10^8 are in results/q1e9_ckpt.txt.

## Method

Dynamic programming in C++ (code/qseq.cpp): array Q[1..N] of int32, loop n=3..N,
with index checks i1=n-Q[n-1], i2=n-Q[n-2]. A bitset (byte array) `seen` of size N+1
tracks attained values; distinct count incremented on first occurrence. Checkpoints
written every 10^7 (N=10^8 run) / 10^8 (N=10^9 run). Memory ~5 GB for N=10^9;
runtime ~2 min 41 s on one thread. Compiled with g++ -O2.

## Independent verification

- First 10,000 terms exactly match OEIS b-file A005185 (diff empty).
- Independent Python reference (verify/verify_small.py) matches C++ dump for N=2000.
- Die-check: program aborts if any index outside [1,N]; none occurred up to 10^9.

## Reproduction

```sh
cd /home/alexis/Documentos/git/General/erdos/422
g++ -O2 -std=c++17 code/qseq.cpp -o /tmp/opencode/422/qseq
nice -n 10 /tmp/opencode/422/qseq 1000000000 100000000 /tmp/opencode/422/results/q1e9
```

## Context / novelty

Known before:
- OEIS A005185 b-file: 10,000 terms (https://oeis.org/A005185/b005185.txt).
- Existence/well-definedness: n <= 4.40955568128e11 (Mantovanelli, OEIS comment, Dec 14 2026); earlier 3e10 (Carr), 1e10 (Pearce).
- Missing values (A076701): b-file 13,805 missing values <= 99,998 for 1e9 terms; Chaffin computed up to 6e9 terms, missing-value index ratio ~7.39 (https://oeis.org/A076701/b076701.txt).
- Erdős problem page: https://www.erdosproblems.com/422 (asks whether infinitely many integers missed; not known if defined for all n).

Our contribution: exact distinct-attained counts and missing-in-prefix counts at
N=10^8 and 10^9 with checkpoints, plus explicit well-definedness verification
to 10^9. These aggregate counts are not in the OEIS b-files/comments cited above.
They do not resolve the infinite-missing question; they are finite-prefix data.

## Limitations

- Finite prefix only; no proof about infinite missing values.
- "missing in [1,N]" includes values above the current maximum Q, so it is not the
  set of globally missed integers (A076701).
- No independent recomputation at 10^9 with a second implementation (memory/time);
  correctness relies on the same recurrence verified on 10,000 terms and small N.
