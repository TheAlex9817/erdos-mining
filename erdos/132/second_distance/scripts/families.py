"""Exact H2 / H2' evidence in integer lattice families.

H2(n):  m(d_2) <= n        (FALSE, see the Q(sqrt 3) counters in the report)
H2'(n): 3 m(d_2) <= 4 n    (the convex bound of Vesztergombi is 4n/3)

Squared distances are integers, all comparisons exact.  For every family we
report the best (largest) value of 3 m(d2) - 4n and of m(d2) - n.
"""
from itertools import combinations
from exact_util import profile


def square_grid(m):
    return [(i, j) for i in range(m) for j in range(m)]


def rect_grid(a, b):
    return [(i, j) for i in range(a) for j in range(b)]


def tri_patch(r):
    return [(a, b) for a in range(-r, r + 1) for b in range(-r, r + 1)
            if abs(a + b) <= r]


def stats(points, best, name, n):
    mults = [m for _, m in sorted(profile(points).items())]
    if len(mults) < 2:
        return best
    d2 = mults[-2]
    key = (3 * d2 - 4 * n, d2 - n)
    if best is None or key > best[0]:
        best = (key, n, mults, tuple(points))
    return best


def report(name, best, out):
    if best is None:
        line = "%-28s : no set with >= 2 classes" % name
    else:
        key, n, mults, pts = best
        line = "%-28s : best (3*d2-4n, d2-n) = %s  n=%d mults=%s" % (
            name, key, n, mults)
        if key[0] > 0 or key[1] > 0:
            line += "\n    EXAMPLE %s" % (pts,)
    print(line)
    out.append(line)
    return best


def whole_sets(name, gen, out):
    best = None
    for pts in gen:
        best = stats(pts, best, name, len(pts))
    return report(name, best, out)


def subsets(name, points, sizes, out):
    best = None
    total = 0
    for size in sizes:
        for sub in combinations(points, size):
            total += 1
            best = stats(sub, best, name, size)
    line = report(name, best, out)
    out.append("    %d subsets scanned" % total)
    print("    %d subsets scanned" % total)
    return best


if __name__ == "__main__":
    out = []
    whole_sets("square grids 2..20", (square_grid(m) for m in range(2, 21)), out)
    whole_sets("triangular patches 1..8", (tri_patch(r) for r in range(1, 9)), out)
    whole_sets("rectangles a,b<=10",
               (rect_grid(a, b) for a in range(2, 11) for b in range(a, 11)), out)
    subsets("4x4 grid", square_grid(4), range(6, 13), out)
    subsets("5x5 grid", square_grid(5), range(6, 9), out)
    subsets("tri patch r=2", tri_patch(2), range(6, 10), out)
    subsets("tri patch r=3", tri_patch(3), range(6, 8), out)
