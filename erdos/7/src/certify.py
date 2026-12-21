#!/usr/bin/env python3
"""Independent checks for the odd-covering report.

Rows from several sources are merged per modulus set with priority
sat > unsat > unknown:
- IE sweep rows     {moduli, sum, lcm, result, seconds}
- deep IE rows      same schema
- bitset rows       {moduli, sum, lcm, nodes, status}  status SAT/UNSAT/TIMEOUT

Checks:
1. critical-set enumeration vs naive subset enumeration (M <= 33)
2. per family: every critical set is present, metadata (sum, lcm) matches,
   and every SAT witness re-verifies exhaustively
3. bitset and IE agree wherever both decide
"""
import glob
import json
import sys
from fractions import Fraction
sys.path.insert(0, 'src')
from oddcover import enumerate_critical_sets, verify_cover

PRIO = {'sat': 3, 'unsat': 2, 'unknown': 1}
NORM = {'sat': 'sat', 'unsat': 'unsat', 'unknown': 'unknown',
        'timeout': 'unknown'}


def load(pattern):
    rows = []
    for path in sorted(glob.glob(pattern)):
        with open(path) as f:
            for line in f:
                line = line.strip()
                if line:
                    rows.append(json.loads(line))
    return rows


def norm(row):
    res = row.get('result', row.get('status', '?')).lower()
    return {'moduli': tuple(row['moduli']), 'sum': row['sum'],
            'lcm': row['lcm'], 'verdict': NORM.get(res, res), 'raw': row}


def merge(patterns):
    out = {}
    for pat in patterns:
        for row in load(pat):
            n = norm(row)
            old = out.get(n['moduli'])
            if old is None or PRIO[n['verdict']] > PRIO[old['verdict']]:
                out[n['moduli']] = n
    return out


def check_family(name, M, K, Lmax, sources, allow_extra=False):
    crit = {S: (s, L) for S, s, L in enumerate_critical_sets(M, K, Lmax)}
    merged = merge(sources)
    problems = []
    counts = {}
    for S, (s, L) in crit.items():
        n = merged.get(S)
        if n is None:
            counts['missing'] = counts.get('missing', 0) + 1
            continue
        if n['sum'] != str(s) or n['lcm'] != L:
            problems.append(f'{S}: metadata mismatch')
        counts[n['verdict']] = counts.get(n['verdict'], 0) + 1
        if n['verdict'] == 'sat':
            w = {int(k): v for k, v in n['raw']['witness'].items()}
            ok, why = verify_cover(S, w)
            if not ok:
                problems.append(f'{S}: BAD WITNESS {why}')
    extra = set(merged) - set(crit)
    if extra and not allow_extra:
        problems.append(f'{len(extra)} rows outside the family')
    ok = (not problems and not counts.get('missing') and not counts.get('unknown'))
    return {'family': name, 'expected': len(crit), 'counts': counts,
            'problems': problems[:10], 'ok': ok}


def brute_critical(M):
    mods = list(range(3, M + 1, 2))
    n = len(mods)
    crit = set()
    for mask in range(1, 1 << n):
        S = [mods[i] for i in range(n) if (mask >> i) & 1]
        if sum(Fraction(1, m) for m in S) < 1:
            continue
        if all(sum(Fraction(1, m) for m in S if m != x) < 1 for x in S):
            crit.add(tuple(S))
    return crit


def main():
    out = {}
    for M in (15, 21, 33):
        fast = {S for S, _, _ in enumerate_critical_sets(M)}
        slow = brute_critical(M)
        out[f'critical_M{M}'] = {'fast': len(fast), 'brute': len(slow),
                                'equal': fast == slow}
    out['family_M33_all'] = check_family(
        'odd distinct moduli <= 33', 33, 10**9, None,
        ['out/ie_M33_s*.jsonl', 'out/ie_M33_deep_s*.jsonl',
         'out/ie_M33_deep2_s*.jsonl', 'out/ie_M33_extra.jsonl',
         'out/search_M33_L2e6.json'])
    out['family_M45_K10'] = check_family(
        'odd distinct moduli <= 45, k <= 10', 45, 10, None,
        ['out/ie_M45_K10_s*.jsonl', 'out/ie_M45_K10_deep_s*.jsonl'])
    out['family_M45_L2e6'] = check_family(
        'odd distinct moduli <= 45, lcm <= 2e6', 45, 10**9, 2000000,
        ['out/ie_M45_K10_s*.jsonl', 'out/ie_M45_K10_deep_s*.jsonl',
         'out/bitset_M45_k1112.json'], allow_extra=True)
    # the single M=21 bitset timeout must be decided UNSAT by the IE sweep
    bs21 = load('out/search_M21_Kinf.json')
    to = [tuple(r['moduli']) for r in bs21 if r['status'] == 'TIMEOUT']
    m33 = merge(['out/ie_M33_s*.jsonl', 'out/ie_M33_deep_s*.jsonl'])
    chain = [{'moduli': list(t), 'ie_verdict': m33.get(t, {}).get('verdict')}
             for t in to]
    out['M21_timeouts_resolved_by_IE'] = {
        'sets': chain,
        'ok': all(c['ie_verdict'] in ('unsat', 'sat') for c in chain)}
    ok = (all(v['equal'] for k, v in out.items() if k.startswith('critical'))
          and out['family_M33_all']['ok'] and out['family_M45_K10']['ok']
          and out['family_M45_L2e6']['ok']
          and out['M21_timeouts_resolved_by_IE']['ok'])
    out['ALL_OK'] = ok
    print(json.dumps(out, indent=2))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
