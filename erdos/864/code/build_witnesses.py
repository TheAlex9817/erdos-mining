#!/usr/bin/env python3
"""Regenerate results/witnesses_159_200.json and table CSV from base witnesses.

Base sets are the published witnesses (translated as described in README):
- 20-set: report 864 reflected construction with B={0,1,6,10,23,26,34,41,53,55}, T=152.
- 21-set and 22-set: Victor Gomez Estevez submission abdjt6 (VERIFIED 2026-12-21).
For each N=159..200 the base set is translated by N - max(base) so min>=1 and max=N.
If results/exact_extension.json exists, exact values 170..exact_to are applied.
"""
import json, os
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S20 = [x - 1 for x in [1,2,7,11,24,27,35,42,54,56,98,100,112,119,127,130,143,147,152,153]]
S21 = [x - 1 for x in [1,2,5,12,14,32,37,56,71,77,85,93,99,114,133,138,156,158,165,168,169]]
S22 = [x - 1 for x in [1,5,11,13,14,30,41,56,61,79,93,100,114,132,137,152,163,179,180,182,188,192]]

def reps(A):
    c = Counter()
    A = list(A)
    for i, a in enumerate(A):
        for b in A[i:]:
            c[a + b] += 1
    return {s: v for s, v in c.items() if v > 1}

def main():
    ex_path = os.path.join(ROOT, 'results', 'exact_extension.json')
    exact_to = 169
    if os.path.exists(ex_path):
        ex = json.load(open(ex_path))
        if ex.get('completed') and ex.get('total_solutions') == 0:
            exact_to = ex['exact_to']
    wits = []
    for n in range(159, 201):
        if n <= 168:
            base, bmax, size = S20, 152, 20
            prov = '20-set from Erdős Problem a Day report 864 (B={0,1,6,10,23,26,34,41,53,55}, reflected at T=152), shifted to max n'
        elif n <= 191:
            base, bmax, size = S21, 168, 21
            prov = '21-set from Víctor Gómez Estévez submission abdjt6 (VERIFIED 2026-12-21), shifted to max n'
        else:
            base, bmax, size = S22, 191, 22
            prov = '22-set from Víctor Gómez Estévez submission abdjt6 (VERIFIED 2026-12-21), shifted to max n'
        off = n - bmax
        elems = [x + off for x in base]
        rr = reps(elems)
        assert len(rr) == 1
        s, v = next(iter(rr.items()))
        if n <= 169:
            status, exval = 'exact (published, Beltran xa63rk 2026-12-25)', (20 if n <= 168 else 21)
        elif n <= exact_to:
            status, exval = f'exact (this work, diameter exclusion L<=170; plus F(169)=21)', 21
        else:
            status, exval = 'lower_bound_only (upper bound open)', None
        wits.append({'n': n, 'size_lower_bound': size, 'elements': elems,
                     'repeated_sum': s, 'repeated_representations': v,
                     'provenance': prov, 'status': status, 'exact_value': exval})
    data = {'access_date': '2026-12-25',
            'note': 'Verified witnesses for n=159..200. Repeated sums recounted from definition. Translation preserves admissibility; each witness has max element n.',
            'witnesses': wits}
    with open(os.path.join(ROOT, 'results', 'witnesses_159_200.json'), 'w') as f:
        json.dump(data, f, indent=1)
    with open(os.path.join(ROOT, 'results', 'table_159_200.csv'), 'w') as f:
        f.write('n,known_lower_bound,exact_value_or_blank,status,repeated_sum,reps\n')
        for w in wits:
            f.write(f"{w['n']},{w['size_lower_bound']},{'' if w['exact_value'] is None else w['exact_value']},{w['status']},{w['repeated_sum']},{w['repeated_representations']}\n")

if __name__ == '__main__':
    main()
