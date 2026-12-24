# Erdős #1063 / OEIS A389360 — sweep results (k=60..75)

## Claim

For each k in 60..75, n_k (least n >= 2k with (n-i) | C(n,k) for all but exactly one 0<=i<k) equals the value in `results/candidates.tsv`. All 16 are new beyond the published OEIS b-file frontier (k<=59).

## Definition / offset

n_k = least n >= 2k such that among i=0..k-1, exactly one index i has (n-i) ∤ C(n,k). OEIS A389360, offset k>=2.

## Method

Exhaustive minimality sweep over progressions derived from rickyc's lower-bound/progression lemma (forum, 26 Jun + 10 Jul 2026). For each failing index r, every solution lies on n = r + D(k,r)*t where D(k,r) = prod_{p^a||k} p^(a + v_p(C(k-1,r)) + floor(log_p max(r,k-1-r))). Sweep r=0..k-1, wheel pruning (large primes k/2<p<=k), full definitional check on survivors. C code: `code/erdos1063_sweep.c` (gcc -O3). Results: `results/sweep_results.jsonl`.

## Lemma / proof-claim status

rickyc's forum posts (GPT-assisted) prove lower bound p^(a+floor(log_p(k-1))) | (n-e) and stronger divisibility D(k,r) | (n-r), plus e = n mod k. Treated as a search accelerator; minimality conditional on it. Positive control on 24 published terms k=2..20,29,31,47,53,59 (zero mismatches) and exact Python definitional check on all 16 candidates.

## Exact new values

See `results/candidates.tsv` (k, n_k, bad index r=n%k).

## Verification

- Exact Python verifier `verify/erdos1063_verify.py`: selftest green; validity ALL VALID for all 16; bad=[r=n%k].
- Sweep: HIT at exactly candidate for all k=60..75, with candidate counts and timings in `results/sweep_results.jsonl`.
- Positive controls: 24 published terms k=2..20,29,31,47,53,59 re-derived with zero mismatches (`results/positive_controls.jsonl`).

## Novelty / context

- OEIS b-file ends at k=59: https://oeis.org/A389360/b389360.txt
- Problem page: https://www.erdosproblems.com/1063
- Forum proof-claim: https://www.erdosproblems.com/forum/thread/1063/proof-claims (rickyc, 26 Jun 2026 and 10 Jul 2026)
- Repository: https://github.com/TheAlex9817/erdos-mining

## Limitations

- Minimality depends on rickyc's published (AI-assisted) progression lemma; not formally proved here.
- Finite search bound: n <= candidate (exclusive upper bound n_k+1); all candidates confirmed minimal under lemma.
- Machine arithmetic u64; overflow detected.
- k=75 included (completed in 220s).
