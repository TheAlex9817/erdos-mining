#!/usr/bin/env python3
"""Genera copias corruptas de un certificado para el test adversarial."""
import random
import sys

fn = sys.argv[1] if len(sys.argv) > 1 else 'cert19_t14.txt'
p = int(sys.argv[2]) if len(sys.argv) > 2 else 19
lines = open(fn).read().splitlines()
ok = [l for l in lines if l.startswith('OK ')]
assert ok, 'sin lineas OK'

head, _ = ok[0].split('ORD=')
A = [int(x) for x in head.split('A=')[1].split()]
random.seed(0)
bad = None
for _ in range(100000):
    perm = A[:]
    random.shuffle(perm)
    s, seen, rep = 0, set(), False
    for a in perm:
        s = (s + a) % p
        if s in seen:
            rep = True
            break
        seen.add(s)
    if rep:
        bad = perm
        break
assert bad is not None
line = head + 'ORD=' + ' '.join(map(str, bad)) + ' nodes=0'
open('bad_sum.txt', 'w').write(line + '\n' + '\n'.join(lines[1:]) + '\n')

k = next(i for i, l in enumerate(lines) if l.startswith('OK '))
open('bad_missing.txt', 'w').write('\n'.join(lines[:k] + lines[k + 1:]) + '\n')
open('bad_dup.txt', 'w').write('\n'.join(lines + [lines[k]]) + '\n')
print('escrito: bad_sum.txt (sumas repetidas), bad_missing.txt (representante ausente), bad_dup.txt (duplicado)')
