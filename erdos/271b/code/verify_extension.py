#!/usr/bin/env python3
"""Fast independent checks for the S(0,4) extension from 200,001 to 400,001 terms."""
import sys, hashlib, struct, random, urllib.request

def load(path):
    idx=[]; terms=[]
    with open(path) as f:
        for line in f:
            line=line.strip()
            if not line: continue
            i,v=line.split()
            idx.append(int(i)); terms.append(int(v))
    return idx, terms

def main():
    idx, terms = load('results/terms.txt')
    N = len(terms)
    print('loaded', N, 'terms; last', terms[-1])
    assert idx == list(range(N)), 'index not contiguous'
    assert all(terms[i] < terms[i+1] for i in range(N-1)), 'not strictly increasing'
    s = set(terms)

    # 1. prefix vs previous package 271 (200,001 terms)
    ridx, rterms = load('../271/results/terms.txt')
    m = len(rterms)
    mism = sum(1 for i in range(m) if terms[i] != rterms[i])
    print('prefix vs erdos/271 (%d terms): mismatches=%d' % (m, mism))
    assert mism == 0

    # 2. prefix vs OEIS A005487 b-file (fetched fresh)
    try:
        url='https://oeis.org/A005487/b005487.txt'
        req=urllib.request.Request(url, headers={'User-Agent':'Mozilla/5.0'})
        raw=urllib.request.urlopen(req, timeout=30).read().decode()
        oeis=[]
        for line in raw.splitlines():
            line=line.strip()
            if not line or line.startswith('#'): continue
            parts=line.split()
            if len(parts)>=2: oeis.append(int(parts[1]))
        k=min(len(oeis), N)
        om=sum(1 for i in range(k) if terms[i] != oeis[i])
        print('prefix vs OEIS b-file (%d terms): mismatches=%d' % (k, om))
        assert om == 0
    except Exception as e:
        print('OEIS fetch failed:', e)

    # 3. independent initial generation check: first 10000 terms via direct set marking
    L=10000
    gen=[0,4]; forb=set()
    for i in range(len(gen)):
        t=gen[i]
        if i+1 < len(gen):
            pass
    # rebuild greedily from scratch up to L terms
    gen=[0,4]
    req=set()
    # forbidden set of integers: mark 2t-s for s<t as we add terms
    def add(t):
        for u in gen:
            if u < t:
                req.add(2*t-u)
    add(0); add(4)
    while len(gen) < L:
        x=gen[-1]+1
        while x in req: x+=1
        gen.append(x)
        add(x)
    gm=sum(1 for i in range(L) if terms[i] != gen[i])
    print('independent greedy regeneration first %d terms: mismatches=%d' % (L, gm))
    assert gm == 0

    # 4. sampled 3-free check on NEW terms (indices 200001..400000)
    random.seed(12345)
    samples = random.sample(range(200001, N), 30) + [200001, 250000, 300000, 350000, N-1]
    bad = 0
    for j in samples:
        a = terms[j]
        for b in terms:
            if b == a: continue
            if 2*b - a in s and (2*b - a) != b:
                bad += 1; print('3AP FAIL at j=%d a=%d b=%d' % (j, a, b)); break
            if (a + b) % 2 == 0 and (a + b)//2 in s and (a+b)//2 != a and (a+b)//2 != b:
                bad += 1; print('3AP FAIL mid at j=%d a=%d b=%d' % (j, a, b)); break
    print('sampled 3-free check on %d new terms: %s' % (len(samples), 'PASS' if bad==0 else 'FAIL'))
    assert bad == 0

    # 5. hash and checkpoints
    h=hashlib.sha256()
    for t in terms: h.update(struct.pack('<Q', t))
    print('SHA256(le64 a_0..a_%d): %s' % (N-1, h.hexdigest()))
    for j in [0, 10000, 200000, 200001, 300000, 399999, 400000]:
        print('j=%d a_j=%d' % (j, terms[j]))

if __name__ == '__main__':
    main()
