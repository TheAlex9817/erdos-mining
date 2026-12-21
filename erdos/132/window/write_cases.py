#!/usr/bin/env python3
"""Write covering sets / control cases as text for lensc."""
import sys
import lens

def write(path, cases):
    with open(path, "w") as f:
        for c in cases:
            f.write(" ".join(f"{i} {j} {s}" for (i, j, s) in c) + "\n")
    print(path, len(cases), flush=True)

if __name__ == "__main__":
    for k in (3, 4, 5):
        write(f"cases_k{k}.txt", lens.enumerate_cases(k))
    write("control_glued.txt", [[(0, 0, 1), (0, 0, -1)]])
    oct_items = [[(t - 1, 4 - t - 1, s) for t in range(1, 4) for s in (1, -1)]]
    write("control_octagon.txt", oct_items)
