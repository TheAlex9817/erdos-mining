#!/usr/bin/env python3
"""Randomized adversarial check of the shifting lemma at the sizes used:
random 4-uniform families on 13 vertices; after full shifting |H'| >= |H|
and nu(H') <= nu(H) must hold (and H' must be shifted)."""
import random
from itertools import combinations
from check_shifting import shift_fully, is_shifted, matching_number

def main():
    random.seed(1020)
    n, r = 13, 4
    allE = list(combinations(range(n), r))
    bad = 0
    for trial in range(500):
        m = random.randint(1, 80)
        H = set(random.sample(allE, m))
        nu = matching_number(H)
        H2 = shift_fully(n, r, H)
        if not (is_shifted(n, r, H2) and len(H2) >= len(H) and matching_number(H2) <= nu):
            bad += 1
            print("COUNTEREXAMPLE", sorted(H), sorted(H2), nu)
            if bad > 3:
                break
    print(f"random families n={n} r={r}: 500 trials, violations={bad}")

if __name__ == "__main__":
    main()
