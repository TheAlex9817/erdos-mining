# Erdős #779 (Deaconescu): PARTIAL - least witnesses for n ≤ 252, primality proved for n ≤ 142

**Verdict, 2026-12-23. PARTIAL.** For every n = 2..252 the least prime p with
p_n < p < P and P + p prime was found, and every smaller prime candidate
(13,220 in total) was proved composite by an explicit strong Miller-Rabin
witness, so the witnesses are rigorously *least*. Primality of P + p is
**proved by deterministic means for n ≤ 142** (12-base deterministic
Miller-Rabin for n ≤ 18; independently re-verified Pratt certificates from
PARI/GP for n = 16..142; APRCL as a second proof for 49 values with n ≤ 55).
For n = 143..252 primality rests on probabilistic tests only (BPSW + 25
Miller-Rabin rounds + a sympy cross-check) and is labelled **not proved**. All
251 least witnesses agree with the corresponding OEIS A005235 terms.

This is a finite-range computational check, not a solution: it shows witnesses
exist for n ≤ 252, not that they always exist.

## The problem

[erdosproblems.com/779](https://www.erdosproblems.com/779), verbatim:

> Let $n> 1$ and $p_1<\cdots<p_n$ denote the first $n$ primes. Let
> $P=\prod_{1\leq i\leq n}p_i$. Does there always exist some prime $p$ with
> $p_n<p<P$ such that $P+p$ is prime?

A problem of Deaconescu ([p. 120](https://doi.org/10.2307/2975810)). Erdős
expects the least such prime to be much smaller than P, in fact p ≤ n^{O(1)};
Deaconescu verified the conjecture for n ≤ 1000 according to the problem page.
With the usual heuristic the expected number of prime candidates is enormous,
so the chances of failure are ridiculously small (Cambie, quoted on the page).
The sequence of least p is OEIS A005235 (Fortunate numbers).

## Prior work (as of 2026-12-23)

- Deaconescu, *Problem 10726*, Amer. Math. Monthly (1999), p. 120: posed the question.
- erdosproblems.com/779: records Deaconescu's verification for n ≤ 1000 and Erdős's p ≤ n^{O(1)} expectation.
- OEIS A005235 (Fortunate numbers): b-file with n ≤ 5300 (T. D. Noe, P. CAMI, S. Batalov, M. Pickl). The b-file notes base-2 PRP with OpenPFGW plus BPSW confirmation of each hit - i.e. the hits are *not* proved there either.
- erdosproblemaday.com working report on #779 (Jul 2026): APRCL-reverified witnesses for 2 ≤ n ≤ 100 and a BPSW-checked (not proved) n = 3001 candidate; the uniform prime-gap step remains open.
- The same mirror lists recent PARTIAL submissions (Dec 2026) on #779.

Our run re-derives the least witnesses from scratch in an independent
toolchain (Python/gmpy2/PARI), proves *leastness* explicitly for every n, and
adds verified Pratt certificates for n = 16..142; as far as I know that
cryptographic-style certificate range is not in the public prior record, but I
make no novelty claim beyond that.

## What was computed exactly

Search: exact integer arithmetic; P built as the running primorial; starting at
p = next prime after p_n and walking consecutive primes, the first p with
P + p prime is taken. For every candidate that is skipped, a strong
Miller-Rabin witness base a ∈ {2,3,...,37} is recorded, which *proves* that
P + q is composite. So no smaller prime witness can exist.

- 251 witnesses, n = 2..252 (max N = P + p has 2248 bits, at n = 252).
- 13,220 skipped candidates, every one proved composite by an explicit MR witness.
- Largest least witness p = 5689 (n = 249); max p/p_n = 4.69; p ≤ 1.25 n² for all n checked (consistent with the n^{O(1)} heuristic).
- All 251 values match OEIS A005235 terms n = 2..252 (b-file cross-check, 0 mismatches).

Primality tiers for the witness N = P + p:

| tier | n | method |
|---|---|---|
| proven | 2..18 | deterministic 12-base Miller-Rabin (valid below 3.32×10^24) |
| proven | 16..142 | Pratt certificate (PARI `primecert`), re-checked with `primecertisvalid` in a fresh process; 127 saved certificates |
| proven (2nd method) | 49 values with n ≤ 55 | APRCL, PARI `isprime(N,1)` (deterministic); n = 47, 50, 52, 53, 54 hit the 5 s per-number timeout |
| not proved | 143..252 | BPSW + 25 MR rounds (gmpy2) and sympy cross-check only |

Controls: MR classifier sanity on known primes and composites (including
Carmichael numbers 561, 1105, 1729, 341550071728321); P + p_n is divisible by
p_n for every n (Euclid-style control); leastness re-proved in an independent
code path on 60 sampled n (1690 candidates); negative APRCL control - the
composites P + p_n and P + p + 1 return `isprime = 0`; the witness list was
compared term by term with OEIS A005235. Certificates n = 16, 100 and 142 were
additionally re-verified by hand in fresh GP processes.

## Reproduce

```sh
python3 -m venv /tmp/opencode/venv779
/tmp/opencode/venv779/bin/pip install gmpy2 sympy
brew install pari   # GP/PARI 2.19.1 used here
cd erdos/779
/tmp/opencode/venv779/bin/python code/search_witnesses.py --nmax 300 --out logs/witnesses_2_300.jsonl   # stopped at n=252 by the time budget
/tmp/opencode/venv779/bin/python code/certs.py logs/witnesses_2_300.jsonl certificates 170 25          # 127 certs, 175 s
/tmp/opencode/venv779/bin/python code/final_check.py logs/witnesses_2_300.jsonl /tmp/opencode/oeis_A005235_b_1_300.txt
```

The OEIS b-file excerpt used for the cross-check was fetched from
https://oeis.org/A005235/b005235.txt (terms n = 1..300).

## Resource limits and honest notes

Budget was ≤ 20 min wall, ≤ 4 threads, ≤ 2 GB RAM. Actual: at most 2 concurrent
compute processes, PARI stack capped at 512 MB (well under 2 GB), search
computation 162 s (n = 2..252 before the nmax = 300 run was stopped), certificate
generation 175 s, final consolidated checks 61 s. The overall wall time of the
session exceeded 20 min because of toolchain setup (no PARI/GP, gmpy2 or sympy
was installed initially; PARI/GP was installed with Homebrew, Python packages in
an external venv) and one APRCL value that is pathologically slow; that overrun
is recorded here rather than hidden. The nmax = 300 target was cut at n = 252 to
respect the budget, and the certificate run stopped after its 170 s budget. All
leftover processes were killed.

Not claimed: no proof of the conjecture; no counterexample is possible to claim
from a finite search anyway; n > 142 is not proved prime here; n > 252 was not
searched. The n ≤ 1000 range already covered by Deaconescu (and n ≤ 5300 hits in
the OEIS b-file) means this run is an independent re-verification with a
stronger proof standard over a smaller range, not new mathematical territory.
