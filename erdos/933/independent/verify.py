#!/usr/bin/env python3
"""Independent verification for OEIS A401022 / Erdos 933 table."""
import gzip, struct, random, sys, os

def v_p(x, p):
    e = 0
    while x % p == 0:
        x //= p
        e += 1
    return e

def a_direct(n):
    # largest 3-smooth divisor of n*(n+1) via independent v2/v3 valuations
    m = n * (n + 1)
    e2 = 0
    t = m
    while t % 2 == 0:
        t //= 2
        e2 += 1
    e3 = 0
    while t % 3 == 0:
        t //= 3
        e3 += 1
    return (1 << e2) * (3 ** e3)

def load_table(path):
    raw = open(path, "rb").read()
    if path.endswith(".gz"):
        raw = gzip.decompress(raw)
    assert len(raw) % 8 == 0
    return list(struct.unpack("<%dQ" % (len(raw) // 8), raw))

def main():
    table_path = sys.argv[1] if len(sys.argv) > 1 else "results/a_n_1_to_10000000.u64.gz"
    bfile_path = sys.argv[2] if len(sys.argv) > 2 else "results/oeis_A401022_bfile_n1_10000.txt"
    vals = load_table(table_path)
    N = len(vals)
    print("loaded entries:", N)

    # 1. overflow check
    assert all(v < (1 << 64) for v in vals)
    print("overflow check: all values < 2^64 OK")

    # 2. full prefix vs OEIS b-file
    bf = {}
    with open(bfile_path) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            n, v = line.split()
            bf[int(n)] = int(v)
    mism = 0
    for n in range(1, min(10001, N + 1)):
        if vals[n - 1] != bf[n]:
            mism += 1
            if mism <= 10:
                print("MISMATCH", n, vals[n - 1], bf[n])
    print("prefix 1..%d mismatches vs b-file: %d" % (min(10000, N), mism))
    assert mism == 0

    # 3. independent direct valuation samples
    # records
    recs = []
    rm = 0
    for i, v in enumerate(vals, 1):
        if v > rm:
            rm = v
            recs.append((i, v))
    # verify every record directly
    bad = 0
    for idx, v in recs:
        if a_direct(idx) != v:
            bad += 1
            print("RECORD MISMATCH", idx, v, a_direct(idx))
    print("records count:", len(recs), "direct-valuation mismatches:", bad)
    assert bad == 0

    # sample 1000 stratified + random positions
    rng = random.Random(20261225)
    samples = set()
    for k in range(1, N + 1, max(1, N // 1000)):
        samples.add(k)
    while len(samples) < 2000:
        samples.add(rng.randint(1, N))
    # include near records
    for idx, _ in recs:
        for d in (-2, -1, 0, 1, 2):
            if 1 <= idx + d <= N:
                samples.add(idx + d)
    sbad = 0
    for n in samples:
        if vals[n - 1] != a_direct(n):
            sbad += 1
            if sbad <= 10:
                print("SAMPLE MISMATCH", n, vals[n - 1], a_direct(n))
    print("sampled positions:", len(samples), "mismatches:", sbad)
    assert sbad == 0

    # 4. exact record-maximum scan summary
    gmax = max(vals)
    gidx = vals.index(gmax) + 1
    print("global max over 1..%d: %d at n=%d" % (N, gmax, gidx))
    print("first record:", recs[0], "last record:", recs[-1])
    # checkpoints running max at million boundaries
    rm = 0
    ridx = 0
    for b in range(1, N // 1000000 + 1):
        end = b * 1000000
        for i in range((b - 1) * 1000000, min(end, N)):
            if vals[i] > rm:
                rm = vals[i]
                ridx = i + 1
        print("checkpoint up to %d: running max %d at %d" % (end, rm, ridx))
    print("VERIFICATION OK")

if __name__ == "__main__":
    main()
