#!/usr/bin/env python3
"""Positive control for the anchored search: the regular nonagon.

A = V0, B = V4 is a diameter pair.  Every other vertex Vm has |VmA| and
|VmB| among the four classes, so it is an item (i, j, sign).

Checks:
  * the B&B with the nonagon's true profile (9,9,9,9) does NOT prune
    everything, and the true squared distances (u,v,w) lie in one of the
    surviving boxes (else the pruning would be unsound);
  * the item/base bookkeeping matches the hand count (base = (4,4,4,3)).
The numerical location of (u,v,w) uses double precision only to CHOOSE the
box to look at; the pruning itself is exact.
"""
import math
import anchored as A


def nonagon_case():
    ang = [2 * math.pi * m / 9 for m in range(9)]
    V = [(math.cos(t), math.sin(t)) for t in ang]

    def label(i, j):
        d = abs(i - j) % 9
        return min(d, 9 - d) - 1

    items = []
    for m in range(9):
        if m in (0, 4):
            continue
        i, j = label(0, m), label(4, m)
        cr = (V[4][0] - V[0][0]) * (V[m][1] - V[0][1]) - \
             (V[4][1] - V[0][1]) * (V[m][0] - V[0][0])
        assert abs(cr) > 1e-3
        items.append((i, j, 1 if cr > 0 else -1))
    return tuple(sorted(items))


def true_uvw():
    """Squared distances of the nonagon classes, scaled so the diameter is 1."""
    s = [math.sin(math.pi * t / 9) ** 2 for t in range(1, 5)]
    return tuple(v / s[3] for v in s[:3])


def main():
    case = nonagon_case()
    print("nonagon case:", case)
    base = [0, 0, 0, 0]
    for (i, j, s) in case:
        base[i] += 1
        base[j] += 1
    base[3] += 1
    print("base:", base, " (hand count (4,4,4,3))")
    assert base == [4, 4, 4, 3]
    u, v, w = true_uvw()
    print(f"true (u,v,w) ~ ({u:.6f}, {v:.6f}, {w:.6f})")
    for counts, eps, cap in [((9, 9, 9, 9), 20, 200000),
                             ((9, 9, 9, 9), 40, 2000000),
                             ((10, 10, 10, 6), 40, 200000)]:
        nodes, surv = A.bb_case(list(case), counts, cap=cap, eps_bits=eps)
        if counts == (9, 9, 9, 9) and eps == 40:
            inside = False
            for box in surv or []:
                ok = True
                for t, val in enumerate((u, v, w)):
                    lo = box[t][0] / A.D
                    hi = box[t][1] / A.D
                    if not (lo - 1e-9 <= val <= hi + 1e-9):
                        ok = False
                inside = inside or ok
            print("   true point inside a survivor box:", inside)
            assert inside
        print(f"counts={counts} eps={eps}: nodes={nodes} survivors="
              f"{'CAP' if surv is None else len(surv)}")


if __name__ == "__main__":
    main()
