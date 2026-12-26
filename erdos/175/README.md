# Erdős Problem 175 — finite census of f(n) to 10^6

**Status:** partial finite computation. This does **not** solve Erdős Problem 175.
The statement that \(\binom{2n}{n}\) is not squarefree for \(n\ge 5\) is already proved
(Sárközy; Granville–Ramaré; Velammal) and formalised in Lean.  This package concerns only
the open remainder: \(f(n)=\max_p v_p(\binom{2n}{n})\).

## What was computed

For every \(1\le n\le 10^6\):

- \(f(n)\) (largest prime exponent dividing \(\binom{2n}{n}\))
- a witnessing prime \(p\) with \(v_p(\binom{2n}{n})=f(n)\)

Results are in `results/f_table.csv` (1,000,000 rows).

Headline finite data (within \(1\le n\le 10^6\)):

- \(\max f(n)=19\), first attained at \(n=524287=2^{19}-1\), witness \(p=2\)
  (records are \(n=2^k-1\), \(f=k\), for \(k=1,\dots,19\)).
- \(\min_{5\le n\le 10^6} f(n)/\ln n = 3/\ln(540928)\approx 0.2272548\),
  attained at \(n=540928\) with \(f(n)=3\).
- Distribution of \(f(n)\): see `results/stats.json`.
- Dyadic-block minima and largest \(n\) for each small \(f\) value: see `results/stats.json`.

## Method

Recurrence:
\[
\binom{2(n+1)}{n+1}=\binom{2n}{n}\cdot \frac{2(2n+1)}{n+1}.
\]
Prime exponents of the current central binomial coefficient are maintained with a
smallest-prime-factor (SPF) sieve up to \(2\cdot 10^6\).  Exponent multisets are
kept so \(f(n)\) and a witness are available in amortised \(O(1)\) per \(n\).

Independent verification (`code/verify.py`) uses Legendre's formula
\(v_p(\binom{2n}{n})=\sum_k(\lfloor 2n/p^k\rfloor-2\lfloor n/p^k\rfloor)\),
a fresh Eratosthenes sieve, full recompute for \(n\le 2000\), witness-valuation
check for all \(10^6\) rows, and 500 deterministic random full recomputes. All checks passed.

## Files

- `code/compute.py` — main census
- `code/verify.py` — independent verifier
- `results/f_table.csv` — full table (\(n, f(n),\) witness prime)
- `results/records.csv` — record maxima
- `results/stats.json` — statistics
- `logs/` — commands, source snapshots, output
- `manifest.sha256` — SHA-256 of all package files

## Reproduce

```bash
cd /home/alexis/Documentos/git/General/erdos/175
nice -n 10 python3 code/compute.py
nice -n 10 python3 code/verify.py
sha256sum -c manifest.sha256
```

## Limitations

Finite computation only.  Does not establish \(f(n)\gg \log n\) for all \(n\)
(the open question).  No odd-prime-square census beyond known results is claimed.
The witness prime is one prime attaining the maximum; ties are broken by smallest prime.
PYEOF
echo done