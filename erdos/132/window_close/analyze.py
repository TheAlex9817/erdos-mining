#!/usr/bin/env python3
"""Corner structure of each survivor case (see README of window_close)."""
import sys
from collections import Counter

def parse(path):
    cases = []
    for line in open(path):
        v = list(map(int, line.split()))
        if not v: continue
        cases.append([tuple(v[3*t:3*t+3]) for t in range(len(v)//3)])
    return cases

def groups(case):
    g = Counter(); bad = []
    for (i,j,s) in case:
        if i >= 2 and j >= 2: bad.append((i,j,s)); continue
        if i >= 2: g['A'] += 1
        elif j >= 2: g['B'] += 1
        else: g['E+' if s > 0 else 'E-'] += 1
    return g, bad

if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "../window/survivor_cases.txt"
    cases = parse(path)
    print(f"{len(cases)} cases")
    stats = Counter()
    for idx, c in enumerate(cases):
        g, bad = groups(c)
        a,b,ep,em = g['A'], g['B'], g['E+'], g['E-']
        nA = Counter(i for (i,j,s) in c)
        nB = Counter(j for (i,j,s) in c)
        cnt = {t: 11 - nA[t] - nB[t] for t in range(4)}
        tiny = a*(a-1)//2 + b*(b-1)//2 + ep*(ep-1)//2 + em*(em-1)//2
        need = cnt[2] + cnt[3]
        stats[(a,b,ep,em)] += 1
        flag = "OK" if tiny >= need else "CONTRADICTION"
        print(f"case {idx:3d}: a={a} b={b} e+={ep} e-={em}  cnt={[cnt[t] for t in range(4)]} "
              f"tiny={tiny} need23={need}  {flag}" + (f" BAD={bad}" if bad else ""))
    print("\ngroup combinations:", dict(stats))
