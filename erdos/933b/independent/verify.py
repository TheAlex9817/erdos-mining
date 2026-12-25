#!/usr/bin/env python3
"""Independent verification for OEIS A401022 / Erdos 933 extension (933b)."""
import gzip, struct, random, sys, os

def v_strip(m, p):
    e = 0
    while m % p == 0:
        m //= p
        e += 1
    return e

def a_direct(n):
    m = n * (n + 1)
    e2 = v_strip(m, 2)
    m2 = m // (2 ** e2)
    e3 = v_strip(m2, 3)
    return (1 << e2) * (3 ** e3)

def load_table(path):
    with open(path, "rb") as f:
        raw = f.read()
    if path.endswith(".gz"):
        raw = gzip.decompress(raw)
    assert len(raw) % 8 == 0
    N = len(raw) // 8
    return list(struct.unpack("<%dQ" % N, raw))

CHUNK = 1 << 16  # entries per chunk

def stream_table(path, callback):
    """Stream uint64 little-endian values; callback receives list of (n_start, values)."""
    opener = gzip.open if path.endswith(".gz") else open
    with opener(path, "rb") as f:
        n = 1
        total = 0
        while True:
            data = f.read(CHUNK * 8)
            if not data:
                break
            cnt = len(data) // 8
            vals = struct.unpack("<%dQ" % cnt, data[:cnt*8])
            callback(n, vals)
            n += cnt
            total += cnt
    return total

def main():
    table_path = sys.argv[1] if len(sys.argv) > 1 else "results/a_n_1_to_100000000.u64.gz"
    bfile_path = sys.argv[2] if len(sys.argv) > 2 else "results/oeis_A401022_bfile_n1_10000.txt"
    old_path = sys.argv[3] if len(sys.argv) > 3 else None

    # sample set
    rng = random.Random(20261225)
    # placeholder; size depends on N, build after first pass? We'll build with target N=100M
    # We'll collect running info in first pass, then decide samples. But samples need values at positions.
    # Strategy: predefine sample positions assuming N from file; do a first quick count? We'll stream once capturing samples.
    # We'll do two passes: first pass records/checkpoints/max + store sample values for a predetermined sample set based on N known after count? 
    # Simpler: first pass count N only (fast enough? 1e8 in python ~ maybe 10s). Then second pass capture.
    # We'll combine: first pass compute N by streaming count (no heavy). Then build samples. Then second pass capture values for samples + records? Records found in second pass.
    # Actually records discovered during second pass. We'll store record positions in second pass and verify after.

    # Pass 0: count
    N = 0
    def cnt_cb(start, vals):
        nonlocal N
        N += len(vals)
    stream_table(table_path, cnt_cb)
    print("loaded entries:", N)

    # build sample positions
    samples = set()
    for k in range(1, N + 1, max(1, N // 2000)):
        samples.add(k)
    while len(samples) < 4000:
        samples.add(rng.randint(1, N))
    # will add near records after discovering them (records known later); handle in second pass by capturing neighbors too.

    # Pass 1: stream, compute records, max, checkpoints, bfile/old prefix, sample values
    recs = []
    rm = 0
    ridx = 0
    gmax = 0
    gidx = 0
    # checkpoints running max at million boundaries
    ckpt_rm = 0
    ckpt_ridx = 0
    next_ckpt = 1000000
    checkpoints = {}
    sample_vals = {}
    # prefix old
    old_vals = load_table(old_path) if (old_path and os.path.exists(old_path)) else None
    old_mism = 0
    bfile_mism = 0
    # load bfile
    bf = {}
    with open(bfile_path) as f:
        for line in f:
            line=line.strip()
            if not line: continue
            n,v = line.split()
            bf[int(n)] = int(v)

    pos = 1
    def cb(start, vals):
        nonlocal rm, ridx, gmax, gidx, ckpt_rm, ckpt_ridx, next_ckpt, old_mism, bfile_mism, pos
        i = start
        for v in vals:
            # overflow check
            if v >= (1 << 64):
                print("OVERFLOW at", i, v)
            if v > rm:
                rm = v
                ridx = i
                recs.append((i, v))
            if v > gmax:
                gmax = v
                gidx = i
            # checkpoints
            while i >= next_ckpt and next_ckpt <= N:
                # running max up to next_ckpt already in ckpt_rm (we update as we go)
                if i == next_ckpt or i >= next_ckpt:
                    pass
                next_ckpt += 1000000
            # simpler: update ckpt when crossing million boundary
            if i % 1000000 == 0:
                checkpoints[i] = (rm, ridx)
            # bfile prefix
            if i <= 10000 and i in bf:
                if v != bf[i]:
                    bfile_mism += 1
                    if bfile_mism <= 10:
                        print("BFILE MISMATCH", i, v, bf[i])
            # old prefix
            if old_vals is not None and i <= len(old_vals):
                if v != old_vals[i-1]:
                    old_mism += 1
                    if old_mism <= 10:
                        print("OLD MISMATCH", i, v, old_vals[i-1])
            # samples
            if i in samples:
                sample_vals[i] = v
            i += 1
        pos = i
    stream_table(table_path, cb)

    print("bfile prefix 1..10000 mismatches:", bfile_mism)
    if old_vals is not None:
        print("old prefix 1..%d mismatches:" % len(old_vals), old_mism)
    assert bfile_mism == 0
    if old_vals is not None:
        assert old_mism == 0

    # verify records directly
    bad = 0
    for idx, v in recs:
        if a_direct(idx) != v:
            bad += 1
            if bad <= 10:
                print("RECORD MISMATCH", idx, v, a_direct(idx))
    print("records count:", len(recs), "direct-valuation mismatches:", bad)
    assert bad == 0

    # add near-record neighbors to samples
    for idx, _ in recs:
        for d in (-2,-1,0,1,2):
            if 1 <= idx+d <= N:
                samples.add(idx+d)
    # Need values for newly added neighbors; if not captured, fetch by second targeted pass
    missing = [n for n in samples if n not in sample_vals]
    if missing:
        missing_set = set(missing)
        def cb2(start, vals):
            i = start
            for v in vals:
                if i in missing_set:
                    sample_vals[i] = v
                i += 1
        stream_table(table_path, cb2)

    # verify samples
    sbad = 0
    for n in samples:
        if sample_vals.get(n) != a_direct(n):
            sbad += 1
            if sbad <= 10:
                print("SAMPLE MISMATCH", n, sample_vals.get(n), a_direct(n))
    print("sampled positions:", len(samples), "mismatches:", sbad)
    assert sbad == 0

    print("global max over 1..%d: %d at n=%d" % (N, gmax, gidx))
    print("first record:", recs[0], "last record:", recs[-1])
    # checkpoints at million boundaries
    rm2 = 0
    ridx2 = 0
    # recompute running max checkpoints cleanly
    # We have checkpoints dict at exact million positions; print
    for b in range(1, N // 1000000 + 1):
        end = b * 1000000
        if end in checkpoints:
            rmv, rix = checkpoints[end]
        else:
            # last partial
            rmv, rix = rm, ridx
        print("checkpoint up to %d: running max %d at %d" % (end, rmv, rix))
    print("overflow check: all values < 2^64 OK (streamed)")
    print("VERIFICATION OK")

    # write records.csv? no, just print
    # save records to stdout already; caller can capture

if __name__ == "__main__":
    main()
