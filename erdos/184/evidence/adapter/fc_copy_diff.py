#!/usr/bin/env python3
"""Compare the Formal Conjectures definitions and proposition copied into the
adapter against the upstream source text, whitespace-normalised."""
import re, sys

def block(path, start_pat, stop_pat=None):
    lines = open(path, encoding='utf-8').read().splitlines()
    out, on = [], False
    for ln in lines:
        if not on and re.search(start_pat, ln):
            on = True
        if on:
            if stop_pat and out and re.search(stop_pat, ln):
                break
            out.append(ln)
            if stop_pat is None and out and ln.strip() == '' and len(out) > 2:
                break
    return out

def norm(lines):
    return ' '.join(' '.join(lines).split())

FC184 = '/home/alexis/erdos138-verify/fc-repo/FormalConjectures/ErdosProblems/184.lean'
FCDEC = '/home/alexis/erdos138-verify/fc-repo/FormalConjecturesForMathlib/Combinatorics/SimpleGraph/Decomposition.lean'
BRIDGE = 'replay/Bridge184.lean'
TARGET = 'replay/Target184.lean'

up_ice = block(FC184, r'^def IsCycleOrEdge')
our_ice = block(BRIDGE, r'^def IsCycleOrEdge')
up_dec = block(FCDEC, r'^def IsDecomposition')
our_dec = block(BRIDGE, r'^def IsDecomposition')
up_thm = block(FC184, r'^theorem erdos_184', r':= by')
our_thm = block(TARGET, r'^theorem erdos_184', r':=')
our_thm = our_thm[:-1] if our_thm and our_thm[-1].strip().startswith(':=') else our_thm

ok = True
for name, up, ours in [('IsCycleOrEdge', up_ice, our_ice),
                       ('IsDecomposition', up_dec, our_dec),
                       ('erdos_184 proposition', up_thm, our_thm)]:
    same = norm(up) == norm(ours)
    ok &= same
    print(f'{name}: {"IDENTICAL" if same else "DIFFERENT"} after whitespace normalisation')
    if not same:
        print('  upstream:', norm(up))
        print('  ours    :', norm(ours))
sys.exit(0 if ok else 1)
