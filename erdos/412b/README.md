# Erdős Problem 412 — component count of the iterated sigma functional graph (OEIS A216200)

## Claim

New exact values of OEIS A216200 (number of disjoint trees under iteration of sigma up to n), extending the previously published frontier 10^7 to 2·10^8:

- a(200000) = 65447 (sample/verification checkpoint)
- a(10^6) = 327165 (reproduces published value)
- a(10^7) = 3272134 (reproduces published value)
- a(5·10^7) = 16362003
- a(10^8) = 32725117
- a(1.5·10^8) = 49086952 (new)
- a(2·10^8) = 65451044 (new)

Definition/offset verified against OEIS: a(1)=1, and for n>1,
a(n) = a(n-1) + 1 - A054973(n), where A054973(n) counts x with σ(x)=n.
Equivalently, iterate n=1..N; c accumulates the number of already seen preimages σ(x)=n; a(n)=n-c.

## Source / definition

- OEIS A216200: "Number of disjoint trees that appear while iterating the sum of divisors function up to n." OFFSET 1,2. Formula by Michel Marcus, Oct 22 2013.
- Erdős problem #412: iterated sigma coalescence question.
- A054973: number of x with σ(x)=n.

## Frontier check (2026-12-25)

Freshly checked on 2026-12-25:

- https://oeis.org/A216200 — last modified Dec 25 2026 (OEIS community page). Published exact values only up to a(10^7)=3272134 (Hasler, Nov 19 2019); b-file covers n=1..10000. A newer formula entry by Ridouane Oudra (Dec 13/14 2026) but no values beyond 10^7.
- https://www.erdosproblems.com/412 — no new computational frontier reported.

No published exact value beyond 10^7 was found in OEIS comments/links or cited papers (Cohen & te Riele 1996). Values at 5·10^7, 10^8, 1.5·10^8 and 2·10^8 are new exact census of component counts.

## Method

C program `code/a216200.c`:

1. Sieve σ(n) for n≤N (O(N log N), uint32; max σ(n)=983162880 ≪ 2^32 for N≤2·10^8).
2. Build indegree array indeg[s]=#{x≥2 : σ(x)=s, s≤N}.
3. Single pass n=1..N: c += indeg[n]; a(n)=n-c.

Memory: two arrays of (N+1) uint32; peak 1563980 KB (~1.49 GB) at N=2·10^8. Time: ~160.7 s user, 2:40 wall at N=2·10^8 (nice -n 10, single thread).

## Reproduction

```bash
cd erdos/412b
gcc -O2 -o code/a216200 code/a216200.c
nice -n 10 ./code/a216200 200000000 results/a_2e8.txt
```

Small verification:

```bash
python3 code/verify.py
python3 code/verify_prefix.py
python3 code/verify_independent.py
```

## Independent verification

- Reproduced all published checkpoints: a(100)=33, a(1000)=333, a(10^4)=3282, a(10^5)=32739, a(10^6)=327165, a(10^7)=3272134.
- Independent Python sieve agrees for N≤200000 (code/verify.py), including all main-program milestones up to 200000.
- Prefix against existing 10^8 package: 0 mismatches for a(10^6), a(10^7), a(5·10^7), a(10^8) (code/verify_prefix.py).
- Overflow/memory safety: max σ(n)=983162880 < 2^32; max indegree=8151 < 2^32; peak RSS 1563980 KB < 4 GB. Observed in logs/run_2e8.log.
- Asymptotic a(N)/N: 0.32725522 at 2·10^8, consistent with Hasler's 0.32721... and Oudra's c=0.327261690...

## Novelty / Context

OEIS A216200 documents values only up to 10^7 (Hasler, 2019) and a b-file for n=1..10000. No published exact value at 5·10^7, 10^8, 1.5·10^8 or 2·10^8 found in OEIS comments/links or cited papers (Cohen & te Riele 1996). Values beyond 10^7 are new exact census of component counts.

Sources:
- https://oeis.org/A216200
- https://www.erdosproblems.com/412
- Cohen, G. L. and te Riele, H. J. J., "Iterating the sum-of-divisors function", Experimental Mathematics 5 (1996), 93-100.
- Hasler, M. F., OEIS A216200 table n=1..10000 and comments (a(10^k) values).
- Oudra, R., OEIS comments Dec 13/14 2026 (asymptotic constant).

## Limitations

- Finite computation only; does not resolve Erdős 412 coalescence conjecture.
- σ values stored as uint32; valid for N≤2·10^8 (max σ(n)≪2^32). For larger N, change to uint64.
- Single-threaded sieve; could be segmented for larger N.
- No values beyond 2·10^8.