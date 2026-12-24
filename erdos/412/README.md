# Erdős Problem 412 — component count of the iterated sigma functional graph (OEIS A216200)

## Claim

New exact values of OEIS A216200 (number of disjoint trees under iteration of sigma up to n):

- a(10^7) = 3272134 (reproduces published value)
- a(5·10^7) = 16362003 (new)
- a(10^8) = 32725117 (new)

Definition/offset verified against OEIS: a(1)=1, and for n>1,
a(n) = a(n-1) + 1 - A054973(n), where A054973(n) counts x with σ(x)=n.
Equivalently, iterate n=1..N; c accumulates the number of already seen preimages σ(x)=n; a(n)=n-c.

## Method

C program `code/a216200.c`:
1. Sieve σ(n) for n≤N (O(N log N), uint32; max σ(n)≪2^32 for N≤10^8).
2. Build indegree array indeg[s]=#{x≥2 : σ(x)=s, s≤N}.
3. Single pass n=1..N: c += indeg[n]; a(n)=n-c.

Memory: ~2 arrays of (N+1) uint32; peak ~783 MB at N=10^8. Time: ~28 s wall at N=10^8 (nice -n 10).

## Reproduction

```bash
cd erdos/412
gcc -O2 -o code/a216200 code/a216200.c
nice -n 10 ./code/a216200 100000000 results/a_1e8.txt
```

Small verification:
```bash
python3 code/verify.py
```

## Independent verification

- Reproduced all published checkpoints: a(100)=33, a(1000)=333, a(10^4)=3282, a(10^5)=32739, a(10^6)=327165, a(10^7)=3272134.
- Independent Python sieve agrees for N≤2000.
- Asymptotic a(N)/N: 0.32725117 at 10^8, consistent with Hasler's 0.32721...

## Novelty / Context

OEIS A216200 documents values only up to 10^7 (Hasler, 2019) and a b-file for n=1..10000. No published exact value at 5·10^7 or 10^8 found in OEIS comments/links or cited papers (Cohen & te Riele 1996). Values beyond 10^7 are new exact census of component counts.

Sources:
- https://oeis.org/A216200
- https://www.erdosproblems.com/412
- Cohen, G. L. and te Riele, H. J. J., "Iterating the sum-of-divisors function", Experimental Mathematics 5 (1996), 93-100.
- Hasler, M. F., OEIS A216200 table n=1..10000 and comments (a(10^k) values).

## Limitations

- Finite computation only; does not resolve Erdős 412 coalescence conjecture.
- σ values stored as uint32; valid for N≤10^8 (max σ(n)≪2^32). For larger N, change to uint64.
- Single-threaded sieve; could be segmented for larger N.
EOF