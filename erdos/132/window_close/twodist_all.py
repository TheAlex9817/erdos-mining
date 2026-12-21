#!/usr/bin/env python3
"""Run the exact two-distance check on every colouring (no symmetry reduction)."""
from itertools import combinations
import twodist as T

def run_all(n):
    pairs = list(combinations(range(n), 2))
    bad = 0
    for mask in range(1 << len(pairs)):
        bits = {frozenset(p): (mask >> b) & 1 for b, p in enumerate(pairs)}
        if not T.check_coloring(n, bits): bad += 1
    print(f"n={n}: all {1 << len(pairs)} colourings checked, {bad} with a PSD rank<=2 root at some t > 1", flush=True)
    return bad

if __name__ == "__main__":
    b5 = run_all(5)   # positive control: pentagon must appear (12 labeled colorings = 120/10 automorphisms)
    b6 = run_all(6)   # lemma: must be 0
    print("CONTROL", "PASS" if b5 == 12 else "FAIL", "| LEMMA", "PROVED" if b6 == 0 else "FAILED")
