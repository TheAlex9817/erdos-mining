#!/usr/bin/env python3
"""Independent verification for A401022 extension to n=200,000,000 (933c)."""
import gzip, struct, random, sys, os

def v_strip(m, p):
    e = 0
    while m % p == 0:
        m //= p; e += 1
    return e

def a_direct(n):
    m = n * (n + 1)
    e2 = v_strip(m, 2); m2 = m // (2 ** e2)
    e3 = v_strip(m2, 3)
    return (1 << e2) * (3 ** e3)

def chunks(path, chunk=1 << 16):
    opener = gzip.open if path.endswith('.gz') else open
    with opener(path, 'rb') as f:
        while True:
            data = f.read(chunk * 8)
            if not data: break
            cnt = len(data) // 8
            if len(data) != cnt * 8: raise ValueError('bad len')
            yield struct.unpack('<%dQ' % cnt, data)

def main():
    new_path = sys.argv[1] if len(sys.argv) > 1 else 'results/a_n_1_to_200000000.u64.gz'
    ref_path = sys.argv[2] if len(sys.argv) > 2 else 'results/reference_933b_1e8.u64.gz'
    bfile = sys.argv[3] if len(sys.argv) > 3 else 'results/oeis_A401022_bfile_n1_10000.txt'
    rng = random.Random(20261225)
    # pre-chosen samples for N=200M
    N = 200_000_000
    samples = set(range(1, N + 1, N // 2000))
    while len(samples) < 3000:
        samples.add(rng.randint(1, N))
    sample_vals = {}
    bf = {}
    for line in open(bfile):
        line = line.strip()
        if line:
            a, b = line.split(); bf[int(a)] = int(b)
    old_iter = chunks(ref_path)
    old_buf = []
    old_pos = 0
    old_mism = 0; bf_mism = 0
    rm = 0; ridx = 0; gmax = 0; gidx = 0
    recs = []
    idx = 0
    for chunk in chunks(new_path):
        for v in chunk:
            idx += 1
            # old prefix compare
            if idx <= 100_000_000:
                while old_pos < idx:
                    old_buf = next(old_iter)
                    old_pos += len(old_buf)
                # old_buf covers [old_pos-len+1..old_pos]
                off = idx - 1 - (old_pos - len(old_buf))
                if old_buf[off] != v:
                    old_mism += 1
                    if old_mism <= 5: print('OLD MISMATCH', idx)
            if idx <= 10000 and idx in bf and v != bf[idx]:
                bf_mism += 1
                if bf_mism <= 5: print('BFILE MISMATCH', idx, v, bf[idx])
            if v > rm:
                rm = v; ridx = idx; recs.append((idx, v))
            if v > gmax:
                gmax = v; gidx = idx
            if idx in samples:
                sample_vals[idx] = v
    print('entries streamed:', idx)
    assert idx == N, idx
    print('bfile prefix 1..10000 mismatches:', bf_mism)
    print('old prefix 1..1e8 mismatches:', old_mism)
    assert bf_mism == 0 and old_mism == 0

    bad = 0
    for i, v in recs:
        if a_direct(i) != v:
            bad += 1
            if bad <= 5: print('RECORD MISMATCH', i, v, a_direct(i))
    print('records:', len(recs), 'direct mismatches:', bad)
    assert bad == 0

    sbad = 0
    for n in samples:
        if sample_vals.get(n) != a_direct(n):
            sbad += 1
            if sbad <= 5: print('SAMPLE MISMATCH', n, sample_vals.get(n), a_direct(n))
    print('samples checked:', len(samples), 'mismatches:', sbad)
    assert sbad == 0

    newrecs = [r for r in recs if r[0] > 100_000_000]
    print('global max:', gmax, 'at n=', gidx)
    print('first record:', recs[0], 'last record:', recs[-1])
    print('new records beyond 1e8:', len(newrecs))
    print('VERIFICATION OK')
    return recs

if __name__ == '__main__':
    recs = main()
    # write records.csv if desired
    with open('results/records_2e8.csv', 'w') as f:
        f.write('n,a(n)\n')
        for n, v in recs:
            f.write(f'{n},{v}\n')
