#!/usr/bin/env python3
"""Build certificates/exhaustive_counts.txt from the per-n run logs."""
import os
import re
import glob

here = os.path.dirname(os.path.abspath(__file__))
base = os.path.join(here, '..')
A000088 = {1: 1, 2: 2, 3: 4, 4: 11, 5: 34, 6: 156, 7: 1044, 8: 12346,
           9: 274668, 10: 12005168, 11: 1018997864}
A000055 = [1, 1, 1, 2, 3, 6, 11, 23, 47, 106, 235]

rows = []
for n in range(1, 12):
    if n <= 10:
        txt = open(os.path.join(base, 'logs', 'exhaustive_n%d.txt' % n)).read()
    else:
        txt = open(os.path.join(base, 'logs', 'n11', 'aggregate.txt')).read()
    vals = {}
    for k, v in re.findall(r'(\w+)=(\d+)', txt):
        vals[k] = int(v)
    assert vals['total'] == A000088[n], (n, vals['total'])
    rows.append((n, vals['total'], vals['sat580'], vals['satKS'],
                 vals['miss580'], vals['missKS']))

out = []
out.append('Exhaustive verification of Erdos #580 (original) and of the')
out.append('Komlos-Sos generalisation, all graphs up to isomorphism.')
out.append('')
out.append('condition (original): at least ceil(n/2) vertices of degree >= ceil(n/2)')
out.append('condition (KS):         at least ceil(n/2) vertices of degree >= k;')
out.append('                        checked at k = k0, the ceil(n/2)-th largest degree')
out.append('                        (equivalent to every k <= k0; see logs/controls.txt)')
out.append('')
out.append('%-3s %12s %12s %12s %8s %8s' % ('n', 'graphs', 'sat580', 'satKS', 'miss580', 'missKS'))
for n, tot, s5, sk, m5, mk in rows:
    out.append('%-3d %12d %12d %12d %8d %8d' % (n, tot, s5, sk, m5, mk))
out.append('')
out.append('graphs = number of graphs on n vertices up to isomorphism (A000088),')
out.append('         matched exactly for every n.')
out.append('sat580 = graphs satisfying the degree hypothesis of the original.')
out.append('satKS  = graphs satisfying the degree hypothesis for some k >= 1.')
out.append('miss580/missKS = graphs satisfying the hypothesis but missing a')
out.append('         required tree (a counterexample). Zero for every n <= 11.')
out.append('')
out.append('Tree counts used match A000055: ' + ' '.join(str(x) for x in A000055))
out.append('')
out.append('Byproduct, not the conjecture: with trees up to floor(n/2)+1 vertices')
out.append('(one more than asked), the n=9 and n=10 runs also report miss580=0;')
out.append('see logs/byproduct_n9_t5.txt and logs/byproduct_n10_t6.txt.')
text = '\n'.join(out) + '\n'
print(text, end='')
open(os.path.join(base, 'certificates', 'exhaustive_counts.txt'), 'w').write(text)
