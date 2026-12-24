# Erdős #939 — census of coprime triples of 3-powerful numbers

## Claim

Up to `X = 10^12`, the only unordered triple of coprime 3-powerful positive
integers `(a,b,c)` with `a + b = c` (and hence `max(a,b,c) <= X`) is

```
271^3 + 2^3 * 3^5 * 73^3 = 919^3
```

i.e. `19902511 + 756249048 = 776151559`. This is the Nitaj example
(`2^3 * 3^5 * 73^3 + 271^3 = 919^3`). No further primitive triples exist
with `c <= 10^12`.

Counts (unordered, `a < b`, `gcd(a,b)=1`):

| X       | #3-powerful <= X | #triples |
|---------|------------------|----------|
| 10^9    | 3721             | 1        |
| 10^10   | 8348             | 1        |
| 10^11   | 18589            | 1        |
| 10^12   | 41136            | 1        |

## Definition and convention

- `r`-powerful number: if prime `p | n` then `p^r | n`. Here `r = 3`.
  `1` is included (vacuously).
- Triple is "coprime" meaning `gcd(a,b)=1`; since `c = a+b`, this implies
  pairwise coprimality (`gcd(a,c)=gcd(b,c)=1`).
- Unordered: `a+b=c` is symmetric in `a,b`, so each pair is counted once
  with `a < b`. `a=b` is impossible under coprimality except `a=b=1`,
  giving `c=2` (not 3-powerful).
- Bound: `max(a,b,c) <= X`; since `c = a+b` is the largest, this reduces to
  `c <= X`.

## Method

1. Generate all 3-powerful numbers `<= X`. A number is 3-powerful iff every
   prime divisor `p` appears with exponent `>= 3`. Since `p^3 <= n <= X`,
   all prime factors satisfy `p <= X^(1/3)`. We sieve primes up to
   `floor(X^(1/3))` and recurse, multiplying by `p^e` for `e >= 3`, over
   strictly increasing primes. This yields the exact set (unique prime
   factorization guarantees no duplicates).
2. Store the sorted list in a hash set.
3. Iterate all unordered pairs `a < b` from the list; if `a+b <= X` and
   `a+b` is in the set and `gcd(a,b)=1`, record `(a,b,a+b)`.

Complexity: `O(N^2)` pair checks; `N ~ 4.1e4` at `X=1e12`, feasible in C++.

Code: `code/census.cpp`. Compile: `g++ -O2 -std=c++17 code/census.cpp -o census`.
Run: `./census 1000000000000 results/triples_1e12.txt`.

## Independent verification

- `code/verify.py` checks every recorded triple: `a+b=c`, `gcd(a,b)=1`, and
  that `a,b,c` are 3-powerful by direct prime factorization.
- Independent re-enumeration in Python (different implementation) up to `10^7`
  gives `0` triples, consistent with the C++ result (the Nitaj example is
  `~7.76e8`).
- The single triple factors as `271^3`, `2^3 3^5 73^3`, `919^3`, matching the
  published Nitaj construction.

## Novelty / Context

Problem #939 asks (third question) whether there are infinitely many triples of
coprime 3-powerful numbers `a,b,c` with `a+b=c`. Nitaj [Ni95] proved yes and
gave the family containing `2^3*3^5*73^3 + 271^3 = 919^3`. Cohn [Co98] gave
infinitely many with none perfect cubes; Walsh [Wa24] another construction.

Known exhaustive-ish statements found in comments:
- For `r=4`, an exhaustive search showed no coprime 4-powerful `a+b=c` with
  `max < 10^14` (Cambie/Kitamura comment on the problem page).
- For `r=5`, exhaustive up to `10^16` found only two solutions with pairwise
  non-coprime variants.

We are not aware of a published exhaustive census of primitive 3-powerful
triples `a+b=c` up to `10^12`. Our result reports that, up to that bound,
only the Nitaj example occurs. This is a finite computational census, not a
proof of infinitude (already known) nor a claim about larger bounds.

Sources:
- Problem page: https://www.erdosproblems.com/939
- Forum thread: https://www.erdosproblems.com/forum/thread/939
- Nitaj (1995): "On perfect powers in linear recurrence sequences", Acta
  Arithmetica — cited on problem page as [Ni95].
- Cohn (1998): cited as [Co98].
- Walsh (2024): arXiv:2404.03970, cited as [Wa24].
- OEIS A036966 (3-powerful numbers), A297867.
- Kitamura/Cambie comments on the problem page (r=4 exhaustive to 10^14,
  r=5 to 10^16).

## Limitations

- Finite bound `10^12`; no claim beyond.
- Unordered triples only; ordered pairs would double count (none here beyond
  the symmetric pair).
- `1` included as 3-powerful; no effect on counts (no triple involves 1).
- Generation assumes all prime factors `<= X^(1/3)`; valid for 3-powerful.
- Not a proof of the infinitude question (already resolved by Nitaj).

## Reproduction

See `logs/run.log`. Full verification: `python3 code/verify.py`.
