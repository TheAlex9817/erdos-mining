#!/usr/bin/env python3
"""Generate explicit extremal Sidon subsets of {1,...,N} for N=0..587.

Witnesses for N<=586 use the optimal Golomb rulers in OEIS A106683 rows
1..28, shifted by +1.  For N=587 we also use the 28-mark optimal ruler:
the endpoint-gap lemma (see verify.py / README.md) proves h(587)=28 using
OGR(28)=585 and the distinct endpoint differences, so a size-28 witness is
extremal there too.
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RES = os.path.join(ROOT, "results")


def parse_bfile(path):
    d = {}
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            a, b = line.split()
            d[int(a)] = int(b)
    return d


def main():
    # Optimal rulers A106683: 406 flattened values, rows of sizes 1..28.
    vals = [int(line.split()[1]) for line in open(os.path.join(RES, "ref_oeis_A106683_marks.txt")) if line.strip()]
    rows = {}
    idx = 0
    for n in range(1, 29):
        rows[n] = vals[idx:idx + n]
        idx += n
    assert idx == len(vals) == 406

    h = parse_bfile(os.path.join(RES, "ref_oeis_A143824_b.txt"))
    assert sorted(h) == list(range(0, 587))

    out = []
    for N in range(0, 588):
        if N == 0:
            k = 0
        elif N <= 586:
            k = h[N]
        else:
            k = 28  # proved h(587)=28
        if k == 0:
            marks = []
        else:
            marks = [x + 1 for x in rows[k]]
        assert len(marks) == k
        if marks:
            assert marks[0] >= 1 and marks[-1] <= N
        out.append(f"{N} {k} :" + ("" if not marks else " " + " ".join(map(str, marks))))

    path = os.path.join(RES, "extremal_sidon_sets_0_587.txt")
    with open(path, "w") as f:
        f.write("# Extremal Sidon subsets of {1,...,N} for N=0..587 (1-based marks).\n")
        f.write("# Line format: N k : m_1 ... m_k. For N<=586 k=A143824(N); for 587 k=28 (proved in verify.py).\n")
        f.write("\n".join(out) + "\n")
    print(f"wrote {path}: {len(out)} rows")


if __name__ == "__main__":
    main()
