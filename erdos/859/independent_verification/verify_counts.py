#!/usr/bin/env python3
"""Independent verification for the Erdos #859 finite-count package.

Three checks, none reusing the main sieve/bitset implementation:

1. For every t <= 50, enumerate all distinct-part partitions of t, form the
   divisibility-minimal LCM antichain M_t, and expand the union of multiples
   by exact inclusion-exclusion in compressed LCM form.
2. Evaluate the exact union counts at every checkpoint N with
   sum_l coeff[l] * floor(N / l), and the exact limiting density with a
   common denominator.  Compare with results/counts_*.tsv and with the table
   in the live erdosproblemaday.com/report/859 page (saved in
   results/live_sources.json).
3. Recompute A_t(100000) directly from each n's divisors <= 50 using a
   boolean subset-sum array (no LCM clauses, no bit operations) and compare.
"""
from __future__ import annotations

import argparse
import json
import math
import time
from fractions import Fraction
from pathlib import Path


def distinct_partitions(total: int, max_part: int | None = None):
    """Generate partitions of total into strictly decreasing distinct parts."""
    if total == 0:
        yield []
        return
    if max_part is None or max_part > total:
        max_part = total
    for p in range(max_part, 0, -1):
        for rest in distinct_partitions(total - p, min(p - 1, total - p)):
            yield [p] + rest


def minimal_lcm_antichain(t: int) -> list[int]:
    lcms = set()
    nparts = 0
    for parts in distinct_partitions(t):
        nparts += 1
        l = 1
        for p in parts:
            l = math.lcm(l, p)
        lcms.add(l)
    minimal: list[int] = []
    for l in sorted(lcms):
        if not any(l % m == 0 for m in minimal):
            minimal.append(l)
    return minimal, nparts


def inclusion_exclusion_coefficients(moduli: list[int]) -> dict[int, int]:
    coeff: dict[int, int] = {}
    for m in moduli:
        old = list(coeff.items())
        delta = {m: 1}
        for l, c in old:
            j = math.lcm(l, m)
            delta[j] = delta.get(j, 0) - c
        for k, v in delta.items():
            nv = coeff.get(k, 0) + v
            if nv == 0:
                coeff.pop(k, None)
            else:
                coeff[k] = nv
    return coeff


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    ap = argparse.ArgumentParser()
    ap.add_argument("--results-dir", default=str(root / "results"))
    ap.add_argument("--tmax", type=int, default=50)
    ap.add_argument("--brute-n", type=int, default=100000)
    args = ap.parse_args()
    results = Path(args.results_dir)
    tmax = args.tmax

    live = json.loads((results / "live_sources.json").read_text())
    report_table = live["erdosproblemaday_report"]["table"]

    summary = json.loads((results / "summary.json").read_text())
    checkpoints = [int(x) for x in summary["checkpoints"]]

    # Load main checkpoint table.
    main_counts: dict[tuple[int, int], int] = {}
    with (results / "counts_checkpoints.tsv").open() as f:
        header = f.readline().strip().split("\t")
        assert header[:3] == ["N", "t", "A_t(N)"]
        for line in f:
            parts = line.rstrip("\n").split("\t")
            main_counts[(int(parts[0]), int(parts[1]))] = int(parts[2])

    t0 = time.time()
    total_partitions = 0
    max_terms = 0
    exact_densities: dict[int, Fraction] = {}
    m_sizes: dict[int, int] = {}
    new_counts: dict[tuple[int, int], int] = {}
    size_mismatches = []

    L = 1
    for p in range(1, tmax + 1):
        L = math.lcm(L, p)

    for t in range(1, tmax + 1):
        M, nparts = minimal_lcm_antichain(t)
        m_sizes[t] = len(M)
        total_partitions += nparts
        coeff = inclusion_exclusion_coefficients(M)
        max_terms = max(max_terms, len(coeff))
        for l, c in coeff.items():
            assert L % l == 0, (t, l)
        # Exact limiting density via common denominator L = lcm(1..tmax).
        num = sum(c * (L // l) for l, c in coeff.items())
        g = math.gcd(num, L)
        dens = Fraction(num // g, L // g)
        exact_densities[t] = dens

        for N in checkpoints:
            val = sum(c * (N // l) for l, c in coeff.items())
            new_counts[(N, t)] = val
            if (N, t) not in main_counts:
                print("MISSING main count", N, t)
                raise SystemExit(1)
            if main_counts[(N, t)] != val:
                print(
                    f"MISMATCH N={N} t={t} main={main_counts[(N,t)]} IE={val}"
                )
                raise SystemExit(1)

        # Frontier table comparison (published report, saved live).
        rt = report_table.get(str(t))
        if rt is not None:
            rep_dens = Fraction(rt["d_t"])
            if rep_dens != dens:
                print(
                    f"REPORT DENSITY MISMATCH t={t} ours={dens} report={rep_dens}"
                )
                raise SystemExit(1)
            if rt["M_t_size"] != len(M):
                size_mismatches.append((t, len(M), rt["M_t_size"]))
        if t % 10 == 0 or t == 1:
            print(
                f"t={t} partitions={nparts} |M_t|={len(M)} "
                f"coeff_terms={len(coeff)} d_t={dens}"
            )

    print(
        f"inclusion-exclusion check PASS: checkpoints={len(checkpoints)} "
        f"x t={tmax}, total_distinct_partitions={total_partitions}, "
        f"max_coeff_terms={max_terms}, seconds={time.time()-t0:.2f}"
    )
    if size_mismatches:
        print("MISMATCH |M_t| against report:", size_mismatches)
        raise SystemExit(1)
    print(f"report table check PASS: all {len(report_table)} exact d_t and |M_t| match")

    # Sharp finite-range minimum from exact densities.
    min_t = min(range(1, tmax + 1), key=lambda x: exact_densities[x])
    minima = [x for x in range(1, tmax + 1) if exact_densities[x] == exact_densities[min_t]]
    print(
        f"min d_t over 1..{tmax}: t={min_t} value={exact_densities[min_t]} "
        f"minimizers={minima}"
    )
    assert min_t == 45 and minima == [45]

    # Exact limiting densities and finite-N comparison files.
    with (results / "exact_densities.tsv").open("w") as f:
        f.write("t\tM_t_size\texact_d_t\texact_d_t_decimal\n")
        for t in range(1, tmax + 1):
            d = exact_densities[t]
            f.write(
                f"{t}\t{m_sizes[t]}\t{d.numerator}/{d.denominator}\t"
                f"{d.numerator / d.denominator:.12f}\n"
            )
    cp_write = []
    if (100000, 1) in new_counts:
        cp_write.append(100000)
    if (1000000, 1) in new_counts:
        cp_write.append(1000000)
    if cp_write:
        with (results / "empirical_vs_exact.tsv").open("w") as f:
            cols = ["t", "exact_d_t"]
            for N in cp_write:
                cols += [f"A_t({N})", f"d_t({N})_fraction", f"d_t({N})_decimal", f"diff({N})"]
            f.write("\t".join(cols) + "\n")
            for t in range(1, tmax + 1):
                d = exact_densities[t]
                row = [str(t), f"{d.numerator}/{d.denominator}"]
                for N in cp_write:
                    c = new_counts[(N, t)]
                    g = math.gcd(c, N)
                    row += [
                        str(c),
                        f"{c // g}/{N // g}",
                        f"{c / N:.12f}",
                        f"{c / N - d.numerator / d.denominator:+.12f}",
                    ]
                f.write("\t".join(row) + "\n")
        print("wrote exact_densities.tsv and empirical_vs_exact.tsv")

    # Reported N-table files must match checkpoint rows.
    for N in (100000, 1000000):
        p = results / f"counts_N{N}.tsv"
        if not p.exists():
            continue
        with p.open() as f:
            f.readline()
            for line in f:
                a = line.rstrip("\n").split("\t")
                t = int(a[0])
                assert int(a[1]) == new_counts[(N, t)]
                assert a[2] == f"{new_counts[(N, t)] // math.gcd(new_counts[(N,t)], N)}/{N // math.gcd(new_counts[(N,t)], N)}"
    print("counts_N100000.tsv / counts_N1000000.tsv consistency PASS")

    # Direct boolean subset-sum recomputation for n <= brute_n.
    t1 = time.time()
    brute = [0] * (tmax + 1)
    for n in range(1, args.brute_n + 1):
        divs = [d for d in range(1, tmax + 1) if d <= n and n % d == 0]
        reach = [False] * (tmax + 1)
        reach[0] = True
        for d in divs:
            for s in range(tmax, d - 1, -1):
                if reach[s - d]:
                    reach[s] = True
        for t in range(1, tmax + 1):
            if reach[t]:
                brute[t] += 1
    for t in range(1, tmax + 1):
        if brute[t] != new_counts[(args.brute_n, t)]:
            print(
                f"BRUTE MISMATCH t={t} brute={brute[t]} IE={new_counts[(args.brute_n,t)]}"
            )
            raise SystemExit(1)
    print(
        f"direct boolean subset-sum check PASS: N={args.brute_n}, "
        f"all t=1..{tmax}, seconds={time.time()-t1:.2f}"
    )

    print("status=PASS")


if __name__ == "__main__":
    main()
