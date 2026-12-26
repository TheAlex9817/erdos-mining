# Erdős #689 — finite infeasibility (n ≤ 400)

**Result (partial):** No choice of residue classes `a_p mod p` (primes `p ≤ n`)
makes every integer in `[1,n]` satisfy at least two congruences, for any
`n ≤ 400`.

## Files
- `body.txt` — claim / checked / not-checked / context (ends `claim=partial`)
- `code/solve.py` — sound backtracking solver
- `code/verify.py` — independent verifier
- `logs/` — source snapshots + commands
- `results/summary.txt` — numeric summary
- `manifest.sha256` — hashes of all files

## Reproduce
```bash
cd /home/alexis/Documentos/git/General/erdos/689
python3 code/verify.py
sha256sum -c manifest.sha256
```

## Method
1. Counting bound: for `n ≤ 136`, `Σ ceil(n/p) < 2n` (primes p≤n) ⇒ infeasible.
2. Backtracking with forward checking for `n = 137..400` ⇒ NO SOLUTION.

## Limits
- Verified only up to `n = 400`. `n ≥ 401` undetermined.
- Does not settle the asymptotic "sufficiently large n" question.
- Single-threaded, `nice -n 10`, < 4 GB RAM, no files > 100 MB.
