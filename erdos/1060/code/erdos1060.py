#!/usr/bin/env python3
"""Erdos #1060 / OEIS A327153: f(n)=#{k: k*sigma(k)=n}.

Enumerate k <= LIMIT_K, compute sigma(k) via divisor-sum sieve, tally n=k*sigma(k)
for n <= LIMIT_N. Output census, records, and list of n with f(n)>=2.
"""
import sys, time, os

LIMIT_K = 1_000_000
LIMIT_N = 1_000_000_000_000  # 10^12

def main():
    t0 = time.time()
    # sigma sieve: sigma[m] = sum of divisors of m
    sigma = [0]*(LIMIT_K+1)
    for d in range(1, LIMIT_K+1):
        for m in range(d, LIMIT_K+1, d):
            sigma[m] += d
    t1 = time.time()
    print(f"sigma sieve done in {t1-t0:.2f}s", flush=True)

    from collections import Counter, defaultdict
    counter = Counter()   # n -> f(n)
    witnesses = defaultdict(list)  # n -> list of k
    max_n = 0
    n_over = 0
    for k in range(1, LIMIT_K+1):
        n = k * sigma[k]
        if n <= LIMIT_N:
            counter[n] += 1
            witnesses[n].append(k)
            if n > max_n:
                max_n = n
        else:
            n_over += 1
    t2 = time.time()
    print(f"tally done in {t2-t1:.2f}s; distinct n={len(counter)}", flush=True)

    # histogram by multiplicity
    hist = Counter()
    for n, f in counter.items():
        hist[f] += 1
    print("histogram f(n):", dict(sorted(hist.items())), flush=True)

    # least n for each f value
    least = {}
    for n, f in counter.items():
        if f not in least or n < least[f]:
            least[f] = n
    print("least n per f:", dict(sorted(least.items())), flush=True)

    # max f
    maxf = max(counter.values())
    maxf_ns = [n for n,f in counter.items() if f==maxf]
    print("max f in range:", maxf, "count of such n:", len(maxf_ns), flush=True)
    print("first few maxf n:", sorted(maxf_ns)[:5], flush=True)

    # records: n where f(n) > running max (sorted)
    recs = []
    cur = 0
    for n in sorted(counter):
        if counter[n] > cur:
            cur = counter[n]
            recs.append((n, cur))
    print("records (n, new max f):", recs, flush=True)

    outdir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results")
    os.makedirs(outdir, exist_ok=True)

    # write census summary
    with open(os.path.join(outdir, "census_summary.txt"), "w") as fh:
        fh.write(f"LIMIT_K={LIMIT_K}\n")
        fh.write(f"LIMIT_N={LIMIT_N}\n")
        fh.write(f"distinct_n={len(counter)}\n")
        fh.write(f"total_preimages={sum(counter.values())}\n")
        fh.write(f"max_n={max_n}\n")
        fh.write(f"k_with_n_over_limit={n_over}\n")
        fh.write(f"max_f={maxf}\n")
        fh.write("histogram (f -> number of n):\n")
        for f in sorted(hist):
            fh.write(f"  {f} {hist[f]}\n")
        fh.write("least_n_per_f:\n")
        for f in sorted(least):
            fh.write(f"  {f} {least[f]}\n")
        fh.write("records (n new_max_f):\n")
        for n, f in recs:
            fh.write(f"  {n} {f}\n")

    # write n with f>=2
    multi = sorted(n for n,f in counter.items() if f>=2)
    with open(os.path.join(outdir, "n_with_f_ge_2.txt"), "w") as fh:
        for n in multi:
            fh.write(f"{n} {counter[n]} " + " ".join(str(k) for k in witnesses[n]) + "\n")
    print(f"n with f>=2: {len(multi)}", flush=True)

    # write sigma table? maybe not needed. Write k sigma for verification sample? skip.
    print(f"total time {time.time()-t0:.2f}s", flush=True)

if __name__ == "__main__":
    main()
