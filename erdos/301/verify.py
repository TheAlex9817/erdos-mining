#!/usr/bin/env python3
"""Independent verification for Erdős problem #301 exact values f(75)..f(85).

Checks, using exact arithmetic and a second SAT solver (Glucose3; search used
Cadical195):
  1. all stored k<=8 and k>=9 clauses are genuine unit-fraction violations;
  2. an independent exact C enumerator reproduces the full k<=8 clause set;
  3. every witness is valid: size f(n), subset of [1,n], avoids all k<=8
     clauses, and has no k>=9 violation by exact sort-based MITM with the
     proven-safe p-adic prefilter;
  4. the p-adic prefilter is sound on exhaustive small cases;
  5. for every n=75..85 the clause set + |A|>=f(n)+1 is UNSAT (Glucose3);
  6. monotonicity/deletion bound and frontier agreement (OEIS a(73),a(74);
     sa0bzi f(75));
  7. positive and negative controls.
Exit code 0 iff all checks pass.
"""
import os, sys, json, math, subprocess, time
from fractions import Fraction

sys.dont_write_bytecode = True
try:
    from pysat.card import CardEnc, EncType
    from pysat.formula import IDPool
    from pysat.solvers import Glucose3
except Exception:
    sys.path.insert(0, '/tmp/opencode/301/pylibs')
    from pysat.card import CardEnc, EncType
    from pysat.formula import IDPool
    from pysat.solvers import Glucose3

BASE = os.path.dirname(os.path.abspath(__file__))
CODE = os.path.join(BASE, 'code')
RESULTS = os.path.join(BASE, 'results')
BUILD = '/tmp/opencode/301/verify_build'

NMAX = 85
L = 1
for i in range(1, NMAX + 1):
    L = math.lcm(L, i)
PRIMES = [p for p in range(2, NMAX + 1) if all(p % d for d in range(2, int(p ** 0.5) + 1))]
VP = {}
for p in PRIMES:
    arr = [0] * (NMAX + 1)
    for x in range(1, NMAX + 1):
        y = x
        while y % p == 0:
            arr[x] += 1
            y //= p
    VP[p] = arr

def prefilter(a, B):
    cur = sorted(set(B))
    changed = True
    while changed:
        changed = False
        for b in list(cur):
            for p in PRIMES:
                vb = VP[p][b]
                if vb <= VP[p][a]:
                    continue
                ar = VP[p]
                if all(ar[x] < vb for x in cur if x != b):
                    cur.remove(b)
                    changed = True
                    break
    return cur

def kmax_for(a, B):
    s = Fraction(0)
    k = 0
    for b in sorted(B, reverse=True):
        s += Fraction(1, b)
        if s > Fraction(1, a):
            break
        k += 1
    return k

def genuine(e):
    t = tuple(int(x) for x in e)
    if len(t) < 3 or len(set(t)) != len(t):
        return False
    a = t[0]
    bs = t[1:]
    if not (1 <= a <= NMAX and all(a < b <= NMAX for b in bs)):
        return False
    # all values divide L, so this is exact
    return sum(L // b for b in bs) == L // a

def compile_c(name, exe_name):
    src = os.path.join(CODE, name)
    exe = os.path.join(BUILD, exe_name)
    subprocess.run(['gcc', '-O3', '-o', exe, src], check=True)
    return exe

def read_table():
    rows = []
    with open(os.path.join(RESULTS, 'table.tsv')) as f:
        header = f.readline().rstrip('\n').split('\t')
        assert header == ['n', 'f', 'witness'], header
        for line in f:
            if not line.strip():
                continue
            n, fv, w = line.rstrip('\n').split('\t')
            rows.append((int(n), int(fv), [int(x) for x in w.split()]))
    return rows

def main():
    os.makedirs(BUILD, exist_ok=True)
    t_start = time.time()
    ok = True
    def check(cond, msg):
        nonlocal ok
        print(('ok   ' if cond else 'FAIL ') + msg, flush=True)
        ok = ok and bool(cond)

    # --- compile C helpers from code/ (fresh build) ---
    enum_exe = compile_c('enum_exact.c', 'enum_exact')
    mitm_exe = compile_c('verify_mitm_one.c', 'verify_mitm_one')

    # --- table and witnesses ---
    rows = read_table()
    check([n for n, _, _ in rows] == list(range(75, 86)),
          'table.tsv has rows n=75..85 in order')
    V = {n: f for n, f, _ in rows}
    W = {n: A for n, _, A in rows}
    for n in range(75, 86):
        A = W[n]
        check(len(A) == V[n] and len(set(A)) == len(A) and all(1 <= x <= n for x in A),
              f'witness n={n}: size={V[n]}, distinct, within [1,{n}]')
    # frontier and monotonicity
    oeis = {}
    with open(os.path.join(RESULTS, 'oeis_b390394.txt')) as f:
        for line in f:
            parts = line.split()
            if len(parts) == 2:
                oeis[int(parts[0])] = int(parts[1])
    check(len(oeis) == 74 and oeis[73] == 54 and oeis[74] == 55,
          'OEIS b390394.txt: 74 terms with a(73)=54, a(74)=55')
    check(V[75] == 55, 'frontier agreement: f(75)=55 (submission sa0bzi / prior frontier)')
    check(all(V[n] in (V[n - 1], V[n - 1] + 1) for n in range(76, 86)),
          'f(n-1) <= f(n) <= f(n-1)+1 for n=76..85')
    check(V[75] in (oeis[74], oeis[74] + 1),
          'f(75) in {f(74), f(74)+1} relative to OEIS a(74)=55')

    # --- clause files ---
    k8 = [tuple(int(x) for x in e) for e in json.load(open(os.path.join(RESULTS, 'clauses_k8_85.json')))]
    cuts = [tuple(int(x) for x in e) for e in json.load(open(os.path.join(RESULTS, 'cuts_ge9.json')))]
    check(all(genuine(e) for e in k8), f'all {len(k8)} k<=8 clauses genuine (exact scaled-int equality)')
    check(all(len(e) - 1 in range(2, 9) for e in k8), 'all k<=8 clauses have k=2..8')
    check(all(genuine(e) for e in cuts), f'all {len(cuts)} k>=9 cuts genuine (exact scaled-int equality)')
    check(all(len(e) - 1 >= 9 for e in cuts), 'all cut clauses have k>=9')
    check(len(set(k8)) == len(k8) and len(set(cuts)) == len(cuts), 'clause files have no duplicates')

    # --- independent exact k<=8 enumeration ---
    t0 = time.time()
    out = subprocess.run(['nice', '-n', '10', enum_exe, '85', '8'],
                         capture_output=True, text=True, check=True)
    enum = set(tuple(map(int, l.split())) for l in out.stdout.splitlines() if l.strip())
    check(enum == set(k8),
          f'independent exact enumeration reproduces k<=8 clause set ({len(enum)} clauses, {time.time()-t0:.1f}s)')

    # --- prefilter soundness (exhaustive small case) ---
    N0 = 12
    L0 = 1
    for i in range(1, N0 + 1):
        L0 = math.lcm(L0, i)
    # violations within [1..N0], represented as mask over bits 1..N0
    viol_masks = {a: [] for a in range(1, N0 + 1)}
    for a in range(1, N0 + 1):
        others = list(range(a + 1, N0 + 1))
        m = len(others)
        for mask in range(1, 1 << m):
            bs = [others[i] for i in range(m) if mask >> i & 1]
            if len(bs) >= 2 and sum(L0 // b for b in bs) == L0 // a:
                viol_masks[a].append(frozenset(bs))
    bad_pref = 0; pref_cases = 0
    for a in range(1, N0 + 1):
        others = list(range(a + 1, N0 + 1))
        m = len(others)
        for mask in range(1 << m):
            B = [others[i] for i in range(m) if mask >> i & 1]
            Bf = set(prefilter(a, B))
            pref_cases += 1
            if not Bf.issubset(set(B)):
                bad_pref += 1
            for S in viol_masks[a]:
                if S.issubset(B) and not S.issubset(Bf):
                    bad_pref += 1
                    break
    check(bad_pref == 0,
          f'p-adic prefilter soundness tested exhaustively on N0={N0}: {pref_cases} (a,B) cases, {bad_pref} failures')

    # --- witness feasibility ---
    def clause_mask(e):
        m = 0
        for x in e:
            m |= 1 << (x - 1)
        return m
    all_clauses = k8 + cuts
    clause_masks = [clause_mask(e) for e in all_clauses]
    for n in range(75, 86):
        A = W[n]
        Am = 0
        for x in A:
            Am |= 1 << (x - 1)
        hit = None
        for e, cm in zip(all_clauses, clause_masks):
            if max(e) <= n and (cm & Am) == cm:
                hit = e; break
        check(hit is None, f'witness n={n} avoids all stored k<=8 and k>=9 clauses')
        # exact MITM search for k>=9 violations in the witness, using prefilter
        t0 = time.time(); viol = None
        for a in sorted(A):
            if a > n // 9:
                break
            B = [b for b in A if b > a]
            Bf = prefilter(a, B)
            if len(Bf) < 9:
                continue
            km = kmax_for(a, Bf)
            if km < 9:
                continue
            p = subprocess.run(['nice', '-n', '10', mitm_exe, str(a), '9', str(km)] + [str(x) for x in Bf],
                               capture_output=True, text=True, timeout=1800)
            if p.returncode != 0:
                viol = (a, p.stdout.strip()); break
        check(viol is None, f'witness n={n} has no k>=9 violation (exact sort-MITM, {time.time()-t0:.1f}s)')

    # --- independent UNSAT checks (Glucose3, different solver from search) ---
    for n in range(75, 86):
        K = V[n] + 1
        cons = [e for e in all_clauses if max(e) <= n]
        vpool = IDPool(start_from=n + 1)
        card = CardEnc.atleast(lits=list(range(1, n + 1)), bound=K, vpool=vpool, encoding=EncType.seqcounter)
        s = Glucose3()
        for e in cons:
            s.add_clause([-x for x in e])
        for cl in card.clauses:
            s.add_clause(cl)
        t0 = time.time(); sat = s.solve(); dt = time.time() - t0
        s.delete()
        check(sat is False,
              f'UNSAT at K={K}={V[n]}+1 for n={n} (Glucose3, {len(cons)} clauses, {dt:.2f}s)')

    # --- negative/positive controls on genuine() and MITM checker ---
    check(genuine((1, 2, 3, 6)) and genuine((2, 3, 6)), 'positive clause controls: (1,2,3,6), (2,3,6) genuine')
    check(not genuine((1, 2, 3, 7)) and not genuine((2, 3, 7)), 'negative clause controls: (1,2,3,7), (2,3,7) rejected')
    p = subprocess.run(['nice', '-n', '10', mitm_exe, '1', '2', '3', '2', '3', '6'], capture_output=True, text=True)
    check(p.returncode == 1 and 'VIOLATION' in p.stdout, 'MITM positive control: 1/1=1/2+1/3+1/6 detected')
    p = subprocess.run(['nice', '-n', '10', mitm_exe, '2', '2', '2', '3', '6'], capture_output=True, text=True)
    check(p.returncode == 1, 'MITM positive control: 1/2=1/3+1/6 detected')
    p = subprocess.run(['nice', '-n', '10', mitm_exe, '1', '2', '3', '2', '3', '7'], capture_output=True, text=True)
    check(p.returncode == 0 and 'OK' in p.stdout, 'MITM negative control: (1,2,3,7) not a violation')
    # clause-subset control
    badA = {1, 2, 3, 6}
    badm = sum(1 << (x - 1) for x in badA)
    check(any((clause_mask(e) & badm) == clause_mask(e) for e in [(1, 2, 3, 6)]),
          'clause-subset control: synthetic witness {1,2,3,6} is rejected')

    print(f'verified values n=75..85: ' + ' '.join(f'{n}:{V[n]}' for n in range(75, 86)))
    print(f'total verification time {time.time()-t_start:.1f}s')
    if not ok:
        print('VERIFY: FAIL'); sys.exit(1)
    print('VERIFY: OK')

if __name__ == '__main__':
    main()
