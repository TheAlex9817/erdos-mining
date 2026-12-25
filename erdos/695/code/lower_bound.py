#!/usr/bin/env python3
"""Conditional lower bound for M_23 derived from the published exact M_22.

If p is prime with H(p) >= 23, then some prime q | p-1 has H(q) >= 22, so
q >= M_22 = 866284735109723 (published exact value).  For q = M_22 the
multiplier k = (p-1)/q is even: k=2 gives 2*M_22+1, which is composite, so
k >= 4 and p >= 4*M_22+1.  For q > M_22, q is an odd prime; checking the
odd candidates M_22 + 2, M_22 + 4, ..., M_22 + 84 are all composite gives
q >= M_22 + 86, hence p >= 2*(M_22+86)+1.  The smaller of the two bounds is
2*(M_22+86)+1 = 1732569470219619.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import chain_tools as ct

M22 = 866284735109723


def main():
    # Prove all odd candidates from M22+2 through M22+84 are composite.
    composite_offsets = {}
    for off in range(2, 86, 2):
        n = M22 + off
        if ct.is_prime(n):
            raise RuntimeError(f"unexpected prime at offset {off}: {n}")
        f = ct.factorint(n)
        prod = 1
        for p, e in f.items():
            prod *= p ** e
        if prod != n or len(f) < 1:
            raise RuntimeError("factorization check failed")
        composite_offsets[str(off)] = {
            "number": n,
            "factors": {str(p): e for p, e in sorted(f.items())},
        }

    # Factor 2*M22+1 (composite) for the q=M22 case.
    m21 = 2 * M22 + 1
    if ct.is_prime(m21):
        raise RuntimeError("2*M22+1 unexpectedly prime")
    f21 = ct.factorint(m21)
    prod = 1
    for p, e in f21.items():
        prod *= p ** e
    if prod != m21:
        raise RuntimeError("factorization of 2*M22+1 failed")

    q_next_lower = M22 + 86
    bound_q_gt = 2 * q_next_lower + 1
    bound_q_eq = 4 * M22 + 1
    final_bound = min(bound_q_gt, bound_q_eq)

    result = {
        "M22": M22,
        "M22_exact_source": "erdosproblemaday submission qpz92x (2026-12-25, VERIFIED); relies on published minimality",
        "odd_composite_offsets_2_to_84": composite_offsets,
        "two_M22_plus_1": {
            "number": m21,
            "factors": {str(p): e for p, e in sorted(f21.items())},
        },
        "q_M22_case_lower_bound": bound_q_eq,
        "q_gt_M22_next_possible_q": q_next_lower,
        "q_gt_M22_case_lower_bound": bound_q_gt,
        "M23_lower_bound": final_bound,
        "note": "Conditional on exact M_22 from published verified claim; valid because M_22 is the least prime with H>=22.",
    }
    with open(os.path.join(ROOT, "results", "lower_bound.json"), "w") as f:
        json.dump(result, f, indent=2, sort_keys=True)
        f.write("\n")
    print(f"M22={M22}")
    print(f"checked composite odd offsets 2..84: {len(composite_offsets)}")
    print(f"2*M22+1 factors: {result['two_M22_plus_1']['factors']}")
    print(f"q=M22 lower bound: {bound_q_eq}")
    print(f"q>M22 -> q >= {q_next_lower}; lower bound: {bound_q_gt}")
    print(f"CONDITIONAL M23 LOWER BOUND >= {final_bound}")


if __name__ == "__main__":
    main()
