#!/usr/bin/env python3
"""Independent exhaustive verification of A401022 for n=300,000,001..400,000,000 (933e)."""
import gzip, struct, sys, json

def a_direct(n):
    m = n * (n + 1)
    e2 = 0
    while (m & 1) == 0:
        m >>= 1; e2 += 1
    e3 = 0
    while m % 3 == 0:
        m //= 3; e3 += 1
    return (1 << e2) * (3 ** e3)

def main():
    start = 300_000_000
    N = 400_000_000
    expected = N - start
    path = 'results/a_n_300000001_400000000.u64.gz'
    idx = start
    count = 0
    mism = 0
    mx = 0; mxi = 0
    first = last = None
    buf = 8 * 1_000_000
    with gzip.open(path, 'rb') as f:
        while True:
            b = f.read(buf)
            if not b:
                break
            if len(b) % 8:
                raise SystemExit('bad byte length')
            c = len(b) // 8
            for v in struct.unpack('<%dQ' % c, b):
                idx += 1
                count += 1
                if first is None:
                    first = (idx, v)
                last = (idx, v)
                if v != a_direct(idx):
                    mism += 1
                    if mism <= 5:
                        print('MISMATCH', idx, v, a_direct(idx))
                if v > mx:
                    mx = v; mxi = idx
    print('range:', start + 1, '..', N)
    print('entries:', count)
    print('first:', first, 'last:', last)
    print('range max:', mx, 'at n=', mxi)
    print('a(300000000) direct:', a_direct(start), 'a(400000000) direct:', a_direct(N))
    print('direct mismatches:', mism)
    # prior global record from 933d
    rows = []
    with open('results/reference_933d_records.csv') as f:
        next(f)
        for line in f:
            line = line.strip()
            if line:
                n, v = map(int, line.split(','))
                rows.append((n, v))
    gm = max(rows, key=lambda r: r[1])
    print('prior records:', len(rows), 'prior global max:', gm)
    print('no new global record in (300M,400M]:', mx < gm[1])
    assert count == expected, (count, expected)
    assert mism == 0
    assert first == (300_000_001, a_direct(300_000_001))
    assert last == (400_000_000, a_direct(400_000_000))
    assert mx < gm[1]
    with open('results/summary.json', 'w') as f:
        json.dump({
            'range_start': start + 1,
            'range_end': N,
            'entries_checked': count,
            'first': first,
            'last': last,
            'range_max': mx,
            'range_max_n': mxi,
            'prior_global_max': gm[1],
            'prior_global_max_n': gm[0],
            'new_global_records': 0,
            'direct_mismatches': mism,
        }, f, indent=2)
    print('VERIFICATION OK')
    return 0

if __name__ == '__main__':
    sys.exit(main())
