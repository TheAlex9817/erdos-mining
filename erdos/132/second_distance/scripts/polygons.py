"""Exact H2 scans for subsets of regular N-gons (and N-gon + centre).

Points are vertices of a regular N-gon of circumradius 1, indexed by
Z_N.  Squared distance between vertices at difference t is
4 sin^2(pi t / N) = 2 - 2 cos(2 pi t / N), and for t, t' in 1..N//2 these
are equal iff t = t'.  So the profile is computed from the difference
counts c_t = #{i : i, i+t in S} (t = 1..N//2), and the centre distance 1
is inserted at position N/6 (merged when 6 | N) because
4 sin^2(pi t/N) < 1  <=>  t < N/6.  Everything is integer arithmetic.
"""
from itertools import combinations


def rot(mask, t, N):
    return ((mask << t) | (mask >> (N - t))) & ((1 << N) - 1)


def ordered_with_center(counts, N, size):
    out = []
    inserted = False
    for t in range(1, N // 2 + 1):
        if not inserted and 6 * t > N:
            out.append(size)
            inserted = True
        if 6 * t == N:
            out.append(counts[t - 1] + size)
            inserted = True
        else:
            out.append(counts[t - 1])
    if not inserted:
        out.append(size)
    return out


def scan(N, sizes, with_center, out_lines):
    best = None
    total = 0
    for size in sizes:
        for comb in combinations(range(N), size):
            mask = 0
            for i in comb:
                mask |= 1 << i
            counts = []
            for t in range(1, N // 2 + 1):
                c = (mask & rot(mask, t, N)).bit_count()
                if 2 * t == N:
                    c //= 2
                counts.append(c)
            n = size + (1 if with_center else 0)
            mults = (ordered_with_center(counts, N, mask.bit_count())
                     if with_center else counts)
            mults = [m for m in mults if m > 0]
            total += 1
            if len(mults) < 2:
                continue
            d2 = mults[-2]
            gap = d2 * 3 - 4 * n            # >0 means 4n/3 fails
            key = (gap, d2 - n)
            if best is None or key > best[0]:
                best = (key, n, mults, tuple(comb))
    line = ("N=%2d centre=%d sizes=%s: %d subsets, best (3*m(d2)-4n, m(d2)-n)=%s"
            % (N, with_center, sizes, total, best[0] if best else None))
    print(line)
    out_lines.append(line)
    if best and (best[0][0] > 0 or best[0][1] > 0):
        ex = ("   example n=%d mults=%s subset=%s"
              % (best[1], best[2], best[3]))
        print(ex)
        out_lines.append(ex)
    return best


if __name__ == "__main__":
    out = []
    for N in (12, 18, 20):
        scan(N, range(6, min(N, 12) + 1), False, out)
        scan(N, range(5, min(N, 12) + 1), True, out)
