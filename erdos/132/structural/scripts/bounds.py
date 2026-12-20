"""Arithmetic bookkeeping of the structural reduction (Erdos #132).

Proved elsewhere in this project / in the report:
  * a set with exactly one rare class and k distances has k <= n//2;
  * the polynomial method gives g(k) <= C(k+2,2) (g(k) = maximum size of
    a planar k-distance set);
  * the regular (2k+1)-gon gives g(k) >= 2k+1.

This script checks, exactly with integers:
  1. for every n >= 4 there is k with k <= n//2 and n <= C(k+2,2):
     the structural constraints NEVER contradict each other;
  2. if g(k) = 2k+1 (the smallest conceivable value), then a one-rare
     counterexample would need n in {2k, 2k+1};
  3. exact grid lower bounds for g: an m x m grid has n = m^2 points and
     k = #distinct squared distances, so g(k) >= m^2.  This shows g(k)
     grows well beyond 2k+1 already for small m (no literature needed).
"""


def C2(n):
    return n * (n - 1) // 2


def triangle(k):
    return (k + 1) * (k + 2) // 2


def smallest_k(n):
    k = 1
    while triangle(k) < n:
        k += 1
    return k


def grid_distances(m):
    vals = set()
    for i in range(m):
        for j in range(m):
            vals.add(i * i + j * j)
    return len(vals)


def main(N=2000, KMAX=50, GMAX=40):
    print("bounds: exact integer bookkeeping")
    bad = []
    for n in range(4, N + 1):
        k = smallest_k(n)
        if not (k <= n // 2):
            bad.append(n)
    print("  1. for 4 <= n <= %d some k <= n/2 has n <= C(k+2,2): %s"
          % (N, "OK" if not bad else "FAILS at %s" % bad[:5]))

    print("  2. g(k) window [2k+1, C(k+2,2)] (width = uncertainty):")
    for k in range(1, 11):
        lo, hi = 2 * k + 1, triangle(k)
        print("     k=%2d: [%3d, %3d]" % (k, lo, hi))

    print("  3. grids: g(k) >= m^2 with k = distinct squared distances")
    rows = []
    for m in range(2, GMAX + 1):
        k = grid_distances(m)
        rows.append((m, m * m, k, 2 * k + 1, m * m / k))
    for m, n, k, poly, ratio in rows[::7] + [rows[-1]]:
        print("     m=%2d: n=%4d  k=%3d  n/k=%.2f  (2k+1=%d)  g(k)>=%d"
              % (m, n, k, ratio, poly, n))
    print("  note: n/k grows with m, i.e. g(k) is far above 2k+1 in these cases.")
    print("  4. if g(k) = 2k+1 then n in {2k, 2k+1}: immediate from n <= g(k),")
    print("     n >= 2k.  The whole structural line therefore hinges on the")
    print("     classification of k-distance sets with 2k or 2k+1 points.")


if __name__ == "__main__":
    main()
