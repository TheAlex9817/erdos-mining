"""Search for k-distance sets with g(k) points inside lattices.

g(5) = 12 and g(6) = 13 are LITERATURE (see pairs.py).  Shinohara (2008)
proved that the 12-point 5-distance set is UNIQUE up to similarity.  Hence
any 12-point 5-distance subset of a lattice is similar to that unique set,
and its profile is the profile of the unique maximum.  This decides whether
(n,k) = (12,5) can be a counterexample (exactly one rare class) or not.

The search below is an exact depth-first enumeration of subsets of a finite
lattice patch, pruning as soon as more than k distinct squared distances
appear.  Squared distances:
  square grid      (dx)^2 + (dy)^2
  triangular lat.  da^2 + da*db + db^2   (60-degree basis)
"""


def square_grid(m):
    return [(i, j) for i in range(m) for j in range(m)]


def tri_patch(r):
    return [(a, b) for a in range(-r, r + 1) for b in range(-r, r + 1)
            if abs(a + b) <= r]


def d2_square(p, q):
    return (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2


def d2_tri(p, q):
    da = p[0] - q[0]
    db = p[1] - q[1]
    return da * da + da * db + db * db


def search(points, dist2, n_target, k_target, cap=200, node_cap=10 ** 8):
    N = len(points)
    index = {}
    pmat = [[0] * N for _ in range(N)]
    for i in range(N):
        for j in range(i):
            d = dist2(points[i], points[j])
            if d not in index:
                index[d] = len(index)
            pmat[i][j] = pmat[j][i] = 1 << index[d]
    sols = []
    nodes = [0]

    def dfs(start, chosen, mask):
        nodes[0] += 1
        if len(sols) >= cap or nodes[0] > node_cap:
            return
        if len(chosen) == n_target:
            if mask.bit_count() == k_target:
                sols.append(tuple(chosen))
            return
        need = n_target - len(chosen)
        for i in range(start, N - need + 1):
            nm = mask
            ok = True
            for j in chosen:
                nm |= pmat[i][j]
                if nm.bit_count() > k_target:
                    ok = False
                    break
            if ok:
                dfs(i + 1, chosen + [i], nm)

    dfs(0, [], 0)
    return sols, nodes[0], index


def profile(points, subset, dist2):
    counts = {}
    for ii in range(len(subset)):
        for jj in range(ii):
            d = dist2(points[subset[ii]], points[subset[jj]])
            counts[d] = counts.get(d, 0) + 1
    return counts


def run(name, points, dist2, n_target, k_target):
    sols, nodes, index = search(points, dist2, n_target, k_target)
    print("%s: n=%d k=%d  -> %d solution(s), %d nodes"
          % (name, n_target, k_target, len(sols), nodes))
    profiles = {}
    for s in sols:
        c = profile(points, s, dist2)
        mults = tuple(m for d, m in sorted(c.items()))
        profiles[mults] = profiles.get(mults, 0) + 1
        rare = sum(1 for m in mults if 1 <= m <= n_target)
        if profiles[mults] == 1:
            coords = [points[i] for i in s]
            print("   profile %-24s rare=%d  coords=%s"
                  % (str(list(mults)), rare, coords))
    return sols, profiles


def main():
    print("Maximal k-distance sets in lattices (exact DFS)")
    print()
    run("square 4x4", square_grid(4), d2_square, 5, 3)
    run("square 5x5", square_grid(5), d2_square, 12, 5)
    run("square 5x5", square_grid(5), d2_square, 13, 6)
    run("tri patch r=2", tri_patch(2), d2_tri, 12, 5)
    run("tri patch r=3", tri_patch(3), d2_tri, 12, 5)
    run("tri patch r=2", tri_patch(2), d2_tri, 13, 6)
    run("tri patch r=2", tri_patch(2), d2_tri, 9, 4)
    print()
    print("Done.")


if __name__ == "__main__":
    main()
