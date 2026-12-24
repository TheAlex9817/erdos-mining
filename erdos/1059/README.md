# Erdős #1059 — exact census of Erdős primes up to 10^10

## Claim

Exact count of Erdős primes (primes p such that p - k! is composite/nonprime for every k>=1 with k! < p) up to 10^10:

**54,634,653** (Erdős primes <= 10^10).

Intermediate checkpoints: see `results/counts.txt`. Counts at 2*10^9 and 5*10^9 are new.

## Method

Segmented sieve up to N=10^10 into a bit-packed primality table (1.17 GB peak RSS), then a single pass over primes p checking p-k! primality for k=1..13 (13! = 6,227,020,800 < 10^10; 14! > 10^10). 1 and 0 treated as nonprime. Compiled with g++ -O2 -march=native. Run with nice -n 10, 2 threads, ~61 s.

## Verification

- Reproduced all 9 published decade counts exactly: 1,1,13,95,901,7875,71140,646242,5901409 (up to 10^9).
- Reproduced first 10000 OEIS terms (up to 1279123) byte-identical to b-file.
- Independent Python/Miller-Rabin checker: count <=10^6 = 7875; spot-checked 147 primes in [9.999e9,1e10].
- Negative control: deliberately altered count (54634652) differs from computed (54634653).

## Novelty / Context

Prior known data (OEIS A064152 comment): counts <=10^j for j=1..9 are 1,1,13,95,901,7875,71140,646242,5901409. b-file has 10000 terms ending at 1279123. No published census beyond 10^9. Our count at 10^10 (and checkpoints at 2e9,5e9) extends the table.

Sources:
- https://oeis.org/A064152
- https://www.erdosproblems.com/1059

## Limitations

Full prime list (54.6M terms, 567 MB) removed from repo; only counts, checkpoints, sum/xor checksums and first 10000 terms retained. Regenerate with code if needed.
