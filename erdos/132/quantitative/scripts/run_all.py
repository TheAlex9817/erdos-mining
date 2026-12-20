#!/usr/bin/env python3
"""One-command certificate for the Erdos #132 quantitative line.

    cd erdos/132/quantitative
    python3 scripts/run_all.py

Runs, with exact arithmetic only:
  * counting_certificate : Lemma 1 vs brute force, the floor(n/2)+s corollary,
                           the arithmetic tightness of R = 2 (odd n),
                           the boundary profile for even n, kmax identity;
  * convex_families      : regular polygons, regular polygon minus a vertex,
                           regular polygon + centre, cyclic sets, triangular
                           caps with a multiplicity above n;
  * enumerate_convex     : exhaustive convex lattice enumeration for n <= 8 on
                           grids up to 5 x 5 (min R, max number of popular
                           classes).
Exit status 0 and a final CERTIFICATE OK line mean every check passed.
"""
import sys

from counting_certificate import verify_all as counting_all
from convex_families import verify_all as families_all
from enumerate_convex import enumerate_n, r_distribution


def main():
    print("=" * 74)
    print("Erdos #132 quantitative line -- exact certificate")
    print("=" * 74)

    print("\n[1] pair counting (exact rational arithmetic)")
    res = counting_all()
    print(f"    Lemma 1 vs brute force over all profiles: {res['pair_bound_vs_bruteforce_cases']} (n,k) cases OK")
    print(f"    corollary k >= floor(n/2)+s: {res['corollary_cases']} (n,s) cases OK")
    print(f"    odd-n tight profiles R=2: {len(res['odd_tight_profiles'])} n values OK")
    print(f"    even-n boundary profiles R=3: {len(res['even_boundary_profiles'])} n values OK")
    print(f"    kmax identity (one rare class): {len(res['kmax_rows'])} n values OK")

    print("\n[2] structured convex families (exact)")
    fam = families_all()
    for key, rows in fam.items():
        print(f"    {key:<22} {len(rows):>4} rows OK")
    print("    triangular caps (r2, n, k, R, N, max multiplicity, max-n):")
    for row in fam["triangular_caps"]:
        print(f"        r2={row[0]:>8}  n={row[1]:>3} k={row[2]:>4} R={row[3]:>4} N={row[4]}"
              f"  max m={row[5]:>4}  max m - n = {row[6]:>3}")

    print("\n[3] exhaustive convex lattice enumeration")
    for n, g in [(4, 3), (5, 3), (6, 4), (7, 4), (8, 5)]:
        stats, best = enumerate_n(n, g)
        total = sum(stats.values())
        print(f"    n={n} g={g}: {total:>6} convex sets, k in [{best['kmin']},{best['kmax']}],"
              f" min R={best['R']}, max popular classes N={best['N']}")
    print("\nCERTIFICATE OK")


if __name__ == "__main__":
    sys.exit(main())
