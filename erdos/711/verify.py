#!/usr/bin/env python3
"""Stdlib-only independent verifier for the Erdős #711 deficient-window witness.

Witness: n=28, t=65, window start a=57399520707. The window is a..a+t-1.
We check:
  (1) For each k in the Hall set S, the multiples of k inside the window are
      exactly as listed and lie in H, with |H| < |S| (Hall deficiency, so no
      system of distinct multiples exists for k=1..n in this window);
  (2) independently, a maximum bipartite matching between k=1..n and window
      positions (edge iff k | a+j) has size < n.
Negative controls: shifting a by 1 must not silently pass the same Hall check.
"""
import json, os, sys

sys.setrecursionlimit(10000)


def max_matching(n, t, a):
    match_to_k = {}

    def try_k(k, seen):
        for j in range(t):
            if (a + j) % k == 0 and j not in seen:
                seen.add(j)
                if j not in match_to_k or try_k(match_to_k[j], seen):
                    match_to_k[j] = k
                    return True
        return False

    size = 0
    for k in range(1, n + 1):
        if try_k(k, set()):
            size += 1
    return size


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    data = json.load(open(os.path.join(here, "results", "witness.json")))
    w = data["witnesses"][0] if "witnesses" in data else data
    n, t, a = w["n"], w["t"], w["a"]
    S = w["S"]
    H_expected = w["H"]
    mult_expected = w["multiples"]

    # (1) Hall check
    H = set()
    for k in S:
        pos = [j for j in range(t) if (a + j) % k == 0]
        assert pos == mult_expected[str(k)], (k, pos, mult_expected[str(k)])
        H.update(pos)
    assert sorted(H) == H_expected, (sorted(H), H_expected)
    assert len(H) < len(S), "no Hall deficiency"

    # (2) independent maximum matching
    mm = max_matching(n, t, a)
    assert mm < n, f"matching of size {mm} exists"

    print(f"OK n={n} t={t} a={a}: |S|={len(S)} |H|={len(H)} "
          f"max matching={mm} < {n}; deficient window => M({n}) >= {t + 2}")

    # Negative control: shifted window must not pass the same Hall check
    H_shift = set()
    for k in S:
        H_shift.update(j for j in range(t) if (a + 1 + j) % k == 0)
    assert not (len(H_shift) < len(S) and sorted(H_shift) == H_expected), \
        "shifted window unexpectedly passes the same Hall check"
    print(f"OK negative control: a+1 does not pass the same Hall check "
          f"(|H'|={len(H_shift)})")

    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
