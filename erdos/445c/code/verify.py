#!/usr/bin/env python3
"""Independent verification for Erdos #445 census to P=2,000,000 (445c)."""
import csv, gzip, math, os, random, sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def inverses(p):
    inv = [0] * p
    for r in range(1, p):
        a, b = r, p
        x0, x1 = 1, 0
        while b:
            q = a // b
            a, b = b, a - q * b
            x0, x1 = x1, x0 - q * x1
        inv[r] = x0 % p
    return inv

def brute_L_slow(p):
    inv = inverses(p)
    maxempty = 0
    for s in range(p):
        window = set()
        empty = 0
        for t in range(p):
            r = (s + t) % p
            window.add(r)
            ok = False
            for a in window:
                if a != 0 and inv[a] in window:
                    ok = True; break
            if ok:
                break
            empty = t + 1
        if empty > maxempty:
            maxempty = empty
    return maxempty + 1

def brute_L_fast(p):
    inv = inverses(p)
    K = -1; maxEmpty = 0
    for i in range(2 * p):
        x = i % p
        if x != 0:
            y0 = inv[x]
            diff = i - y0
            tfloor = diff // p if diff >= 0 else -((-diff + p - 1) // p)
            if tfloor >= 0:
                y = y0 + tfloor * p
                if y <= i and i - y < p and y > K:
                    K = y
        empty = i + 1 if K < 0 else i - K
        if empty > p - 1:
            empty = p - 1
        if empty > maxEmpty:
            maxEmpty = empty
    return maxEmpty + 1

def load_csv(path):
    rows = {}
    with (gzip.open(path, 'rt') if path.endswith('.gz') else open(path)) as f:
        r = csv.DictReader(f)
        for row in r:
            rows[int(row['p'])] = (int(row['L']), int(row['maxempty']), int(row['start_residue']))
    return rows

def main():
    new = load_csv(os.path.join(BASE, 'results', 'scan_2000000.csv'))
    ref = load_csv(os.path.join(BASE, 'results', 'reference_445b_1000000.csv.gz'))
    print('new primes:', len(new), 'max p:', max(new), 'reference primes:', len(ref))
    errs = 0
    def chk(cond, msg):
        nonlocal errs
        if not cond:
            errs += 1; print('FAIL:', msg)

    # 1) prefix equals 445b exactly
    mism = 0
    for p, (L, me, st) in ref.items():
        if new.get(p) != (L, me, st):
            mism += 1
            if mism <= 5: print('PREFIX MISMATCH', p, new.get(p), (L, me, st))
    chk(mism == 0, f'prefix mismatches vs 445b: {mism}')
    print('prefix 445b primes matched:', len(ref), 'mismatches:', mism)

    # 2) brute force small p <= 200
    primes_small = [p for p in range(3, 201) if all(p % d for d in range(2, int(p**0.5)+1))]
    bm = 0
    for p in primes_small:
        Lb = brute_L_slow(p)
        if new[p][0] != Lb:
            bm += 1
            if bm <= 5: print('BRUTE MISMATCH', p, new[p][0], Lb)
    chk(bm == 0, f'brute small mismatches: {bm}')
    print('brute p<=200 checked:', len(primes_small), 'mismatches:', bm)

    # 3) independent O(p) recompute on samples (incl max-L and >1e6)
    ps = sorted(new)
    maxLp = max(ps, key=lambda p: new[p][0])
    maxrp = max(ps, key=lambda p: new[p][0] / (p ** 0.75))
    sample = {47, maxLp, maxrp}
    first_over = [p for p in ps if p > 1000000][:5]
    sample.update(first_over)
    rng = random.Random(4452026)
    for _ in range(15):
        p = rng.choice(ps)
        if p <= 20000:   # keep brute_L_fast cost bounded
            sample.add(p)
    sm = 0
    for p in sorted(sample):
        got = brute_L_fast(p)
        if new[p][0] != got:
            sm += 1
            if sm <= 5: print('FAST MISMATCH', p, new[p][0], got)
    chk(sm == 0, f'independent fast mismatches: {sm}')
    print('independent O(p) samples checked:', len(sample), 'mismatches:', sm, 'maxLp:', maxLp, 'maxrp:', maxrp)

    # 4) inequality L(p) <= p^(3/4) and summary counts
    viol = [p for p, (L, _, _) in new.items() if L > p ** 0.75 + 1e-9]
    chk(len(viol) == 0, f'ratio violations: {len(viol)}')
    print('ratio violations:', len(viol))
    # counts by range
    for bound in [100000, 200000, 1000000, 2000000]:
        sub = [p for p in ps if p <= bound]
        if not sub: continue
        mL = max(new[p][0] for p in sub); mp = max(sub, key=lambda p: new[p][0])
        print(f'range <= {bound}: primes={len(sub)} maxL={mL} at {mp}')
    print('ALL CHECKS PASSED' if errs == 0 else f'CHECKS FAILED ({errs})')
    return 0 if errs == 0 else 1

if __name__ == '__main__':
    sys.exit(main())
