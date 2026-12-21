"""Which (n,k) pairs remain open for Erdos #132.

Necessary conditions for a counterexample (n points, k distances, exactly one
rare class):   2k <= n <= g(k)      (see reduction.py).

g(k) = maximum size of a planar k-distance set.  Inputs:
  LIT   g(1..6) = 3, 5, 7, 9, 12, 13
        k <= 4: regular (2k+1)-gons (Erdos-Fishburn 1996 also covers 5, 6)
        g(5) = 12: Erdos-Fishburn 1996; uniqueness: Shinohara 2008
        g(6) = 13: Erdos-Fishburn conjecture, proved by Wei 2012
        tabulated in OEIS A131628 (offset 0)
  EXACT g(k) >= 2k+1 (regular (2k+1)-gon)
  EXACT g(k) >= m^2 for an m x m grid with k(m) distinct squared distances
  LIT   g(k) <= C(k+2,2) (polynomial method)

For each k the n-interval [2k, inf) is split as
  DEFINITELY OPEN  n <= L(k)          (L = best lower bound on g(k))
  UNDETERMINED     L(k) < n <= U(k)
  EXCLUDED         n > U(k)
"""

KMAX = 20
KLIM = 40
NMAX = 60
GRID_MAX = 40

# Literature values; not verified here except by the identity checks below.
KNOWN_G = {1: 3, 2: 5, 3: 7, 4: 9, 5: 12, 6: 13}


def U(k):
    return (k + 1) * (k + 2) // 2


def grid_distances(m):
    """Distinct squared distances of the m x m grid (m >= 1)."""
    return len({i * i + j * j for i in range(m) for j in range(m)} - {0})


def lower_bounds():
    """Certified lower bounds L(k) for g(k), k = 1..KMAX."""
    L = {k: 2 * k + 1 for k in range(1, KLIM + 1)}
    for m in range(1, GRID_MAX + 1):
        km = grid_distances(m)
        for k in range(max(km, 1), KLIM + 1):
            L[k] = max(L[k], m * m)
    for k, v in KNOWN_G.items():
        if k <= KLIM:
            L[k] = v
    return L


def classify(n, k, L):
    if n < 2 * k:
        return "excluded-count"
    if k in KNOWN_G:
        return "open" if n <= KNOWN_G[k] else "excluded-g"
    if n <= L[k]:
        return "open"
    if n > U(k):
        return "excluded-g"
    return "undetermined"


def main():
    L = lower_bounds()
    print("Erdos #132: open (n,k) pairs")
    print()
    print("g(k) known exactly  [LITERATURA, OEIS A131628]:")
    print("   " + "  ".join("g(%d)=%d" % (k, v) for k, v in sorted(KNOWN_G.items())))
    print("certified lower bounds 2k+1 <= g(k) and grid bounds g(k(m)) >= m^2")
    print("upper bound g(k) <= C(k+2,2)  [LITERATURA: polynomial method]")
    print()
    print(" k   2k    L(k)   U(k)   definitely open n     undetermined n")
    for k in range(1, KMAX + 1):
        lo, hi = 2 * k, L[k]
        und = (hi + 1, U(k)) if hi < U(k) else None
        print(" %2d  %3d   %4d   %4d    [%3d,%3d]            %s"
              % (k, 2 * k, L[k], U(k), lo, hi,
                 "[%d,%d]" % und if und else "-"))
    print()

    print("smallest m with m^2 > 2*k(m)+1 (grid beats the polygon):")
    found = None
    for m in range(2, GRID_MAX + 1):
        if m * m > 2 * grid_distances(m) + 1:
            found = m
            break
    print("   m = %s  (m=%d: n=%d, k=%d, 2k+1=%d)"
          % (found, found, found * found, grid_distances(found),
             2 * grid_distances(found) + 1) if found else "   none up to %d" % GRID_MAX)
    print()

    print("pairs for n <= %d  (open = satisfies 2k <= n <= g(k) with known g):" % NMAX)
    for n in range(3, NMAX + 1):
        op = [k for k in range(1, n // 2 + 1) if classify(n, k, L) == "open"]
        un = [k for k in range(1, n // 2 + 1) if classify(n, k, L) == "undetermined"]
        if op or un:
            print("   n=%2d  open k: %-20s undetermined k: %s"
                  % (n, op, un if un else "-"))
    print()

    print("settled n <= 9 (all candidate pairs):")
    settled = {
        3: "COUNTEREXAMPLE: equilateral triangle (k=1)",
        4: "COUNTEREXAMPLE: glued triangles (k=2)",
        5: "no counterexample [LITERATURA: Erdos-Fishburn]",
        6: "no counterexample [LITERATURA: Erdos-Fishburn]",
        7: "no counterexample [LITERATURA: independent notes, 2026]",
        8: "no counterexample [n8 search + g(3)=7 LIT]",
        9: "no counterexample [n9 search + g(3)=7 LIT]",
    }
    for n in range(3, 10):
        ks = [k for k in range(1, n // 2 + 1) if classify(n, k, L) != "excluded-g"
              and classify(n, k, L) != "undetermined"]
        print("   n=%d: k=%s   %s" % (n, ks, settled[n]))
        assert len(ks) == 1, (n, ks)
    print()

    for k in range(1, KMAX + 1):
        assert classify(2 * k, k, L) == "open", k
        assert classify(2 * k + 1, k, L) == "open", k
    print("check: (2k,k) and (2k+1,k) are definitely open for every k <= %d" % KMAX)
    assert classify(12, 5, L) == "open"
    assert classify(12, 6, L) == "open"
    print("check: (12,5) and (12,6) are both open; (12,5) has k < n//2")
    assert classify(13, 5, L) == "excluded-g"
    assert classify(14, 6, L) == "excluded-g"
    print("check: (13,5) and (14,6) are excluded by g(5)=12, g(6)=13")

    cnt_open = sum(1 for n in range(3, NMAX + 1) for k in range(1, n // 2 + 1)
                   if classify(n, k, L) == "open")
    cnt_und = sum(1 for n in range(3, NMAX + 1) for k in range(1, n // 2 + 1)
                  if classify(n, k, L) == "undetermined")
    print("n <= %d: %d definitely open pairs, %d undetermined pairs"
          % (NMAX, cnt_open, cnt_und))
    print()
    print("Done.")


if __name__ == "__main__":
    main()
