#!/usr/bin/env python3
"""Exact finite counts A_t(N) for Erdos problem #859.

For t = 1..50 and n <= N, t is representable as a sum of distinct divisors
of n iff t is a subset sum of the divisors of n that are <= t.  Since only
divisors <= 50 can occur in a sum equal to t <= 50, a sieve records for each
n a 50-bit divisor mask; a bitset subset-sum DP then produces the reachable
sums in 1..50.

Outputs:
  results/counts_checkpoints.tsv  (N, t, A_t(N), d_t(N), decimal)
  results/counts_N100000.tsv      (if Nmax >= 100000)
  results/counts_N1000000.tsv     (if Nmax >= 1000000)
  results/summary.json
"""
from __future__ import annotations

import argparse
import json
import math
import time
from pathlib import Path

CHECKPOINTS = [1000, 10000, 20000, 50000, 100000, 200000, 500000, 1000000]


def frac_str(num: int, den: int) -> str:
    g = math.gcd(num, den)
    return f"{num // g}/{den // g}"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--nmax", type=int, default=1_000_000)
    ap.add_argument("--tmax", type=int, default=50)
    ap.add_argument(
        "--results-dir",
        default=str(Path(__file__).resolve().parent.parent / "results"),
    )
    args = ap.parse_args()
    nmax, tmax = args.nmax, args.tmax
    results = Path(args.results_dir)
    results.mkdir(parents=True, exist_ok=True)

    checkpoints = [c for c in CHECKPOINTS if c <= nmax]
    t0 = time.time()

    # divisor_mask[n] has bit d set iff d | n, for 1 <= d <= tmax.
    divisor_mask = [0] * (nmax + 1)
    for d in range(1, tmax + 1):
        bit = 1 << d
        for m in range(d, nmax + 1, d):
            divisor_mask[m] |= bit
    t_sieve = time.time()
    print(f"sieve_done seconds={t_sieve - t0:.3f} nmax={nmax} tmax={tmax}")

    full_mask = (1 << (tmax + 1)) - 1
    counts = [0] * (tmax + 1)
    snapshots: dict[int, list[int]] = {}
    cp_set = set(checkpoints)

    for n in range(1, nmax + 1):
        m = divisor_mask[n]
        reachable = 1  # bit 0 = empty sum
        while m:
            lsb = m & -m
            d = lsb.bit_length() - 1
            reachable = (reachable | (reachable << d)) & full_mask
            m ^= lsb
        x = reachable & ~1
        while x:
            lsb = x & -x
            counts[lsb.bit_length() - 1] += 1
            x ^= lsb
        if n in cp_set:
            snapshots[n] = counts[:]
            print(f"checkpoint n={n} t1={counts[1]} t50={counts[tmax]}")

    t_scan = time.time()
    print(f"scan_done seconds={t_scan - t_sieve:.3f} total={t_scan - t0:.3f}")

    # Write checkpoint table.
    cp_path = results / "counts_checkpoints.tsv"
    with cp_path.open("w") as f:
        f.write("N\tt\tA_t(N)\td_t(N)_fraction\td_t(N)_decimal\n")
        for N in checkpoints:
            snap = snapshots[N]
            for t in range(1, tmax + 1):
                c = snap[t]
                f.write(
                    f"{N}\t{t}\t{c}\t{frac_str(c, N)}\t{c / N:.12f}\n"
                )

    # Write the two requested N tables separately.
    written = []
    for N in (100000, 1000000):
        if N <= nmax:
            p = results / f"counts_N{N}.tsv"
            snap = snapshots[N]
            with p.open("w") as f:
                f.write("t\tA_t(N)\td_t(N)_fraction\td_t(N)_decimal\n")
                for t in range(1, tmax + 1):
                    c = snap[t]
                    f.write(
                        f"{t}\t{c}\t{frac_str(c, N)}\t{c / N:.12f}\n"
                    )
            written.append(str(p.relative_to(results.parent)))

    summary = {
        "nmax": nmax,
        "tmax": tmax,
        "checkpoints": checkpoints,
        "sieve_seconds": round(t_sieve - t0, 3),
        "scan_seconds": round(t_scan - t_sieve, 3),
        "total_seconds": round(t_scan - t0, 3),
        "counts_at_nmax": snapshots[nmax][1:],
        "files": ["results/counts_checkpoints.tsv"] + written,
    }
    (results / "summary.json").write_text(
        json.dumps(summary, indent=2) + "\n"
    )
    print("wrote", cp_path)
    for w in written:
        print("wrote", w)
    print("wrote results/summary.json")


if __name__ == "__main__":
    main()
