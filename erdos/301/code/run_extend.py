#!/usr/bin/env python3
import json, os, sys, time
sys.path.insert(0, '/tmp/opencode/301/pylibs')
sys.path.insert(0, '/tmp/opencode/301/work')
from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
from pysat.solvers import Cadical195
from sep_lib import separate, prefilter

BASE = '/tmp/opencode/301'
CLAUSES_PATH = os.path.join(BASE, 'work', 'clauses_k8_85.json')
CUTS_PATH = os.path.join(BASE, 'work', 'cuts_discovered.json')
STATE_PATH = os.path.join(BASE, 'work', 'state.json')
LOG_PATH = os.path.join(BASE, 'work', 'run_extend.log')

def log(msg):
    line = f'{time.strftime("%Y-%m-%d %H:%M:%S")} {msg}'
    print(line, flush=True)
    with open(LOG_PATH, 'a') as f:
        f.write(line + '\n')

def solve_sat(N, K, clauses, timeout=None):
    vpool = IDPool(start_from=N+1)
    card = CardEnc.atleast(lits=list(range(1, N+1)), bound=K, vpool=vpool, encoding=EncType.seqcounter)
    s = Cadical195()
    for e in clauses:
        s.add_clause([-int(x) for x in e])
    for cl in card.clauses:
        s.add_clause(cl)
    return s

def fresh_state():
    allk8 = [tuple(e) for e in json.load(open(CLAUSES_PATH))]
    return {'allk8': allk8, 'cuts': [], 'results': {}}

def load_state():
    if os.path.exists(STATE_PATH):
        st = json.load(open(STATE_PATH))
        st['allk8'] = [tuple(e) for e in st['allk8']]
        st['cuts'] = [tuple(e) for e in st['cuts']]
        return st
    return fresh_state()

def save_state(st):
    json.dump(st, open(STATE_PATH, 'w'))

def clauses_for(N, st):
    cs = [e for e in st['allk8'] if max(e) <= N]
    cs += [e for e in st['cuts'] if max(e) <= N]
    return cs

def find_feasible(N, K, st):
    """CEGAR to find a feasible witness of size >= K, adding k>=9 cuts to st."""
    cuts = [tuple(e) for e in st['cuts']]
    allk8 = st['allk8']
    seen = set(cuts)
    s = solve_sat(N, K, [e for e in allk8 if max(e) <= N] + [e for e in cuts if max(e) <= N])
    it = 0
    while True:
        t0 = time.time()
        sat = s.solve()
        t1 = time.time()
        log(f'N={N} K={K} find it{it} sat={sat} solve={t1-t0:.2f}s cuts={len(cuts)}')
        if not sat:
            s.delete()
            return None
        model = set(s.get_model())
        A = [v for v in range(1, N+1) if v in model]
        t2 = time.time()
        viols = separate(A, N, kmin=9, stop_first=False)
        t3 = time.time()
        log(f'  |A|={len(A)} viols={len(viols)} sep={t3-t2:.2f}s' + (f' first={viols[0]}' if viols else ''))
        if not viols:
            s.delete()
            return A
        newc = 0
        for v in viols:
            if v not in seen:
                seen.add(v)
                cuts.append(v)
                st['cuts'].append(v)
                s.add_clause([-int(x) for x in v])
                newc += 1
        log(f'  added {newc} new cuts')
        if newc == 0:
            raise RuntimeError('only known violations returned')
        save_state(st)
        it += 1

def test_upper(N, K, st):
    """Check whether any feasible set of size >= K exists. If UNSAT return None;
    if feasible return (A, cuts_added_count) with A feasible."""
    cuts = [tuple(e) for e in st['cuts']]
    allk8 = st['allk8']
    seen = set(cuts)
    s = solve_sat(N, K, [e for e in allk8 if max(e) <= N] + [e for e in cuts if max(e) <= N])
    it = 0
    added = 0
    while True:
        t0 = time.time()
        sat = s.solve()
        t1 = time.time()
        log(f'N={N} K={K} upper it{it} sat={sat} solve={t1-t0:.2f}s cuts={len(cuts)}')
        if not sat:
            s.delete()
            return None, added
        model = set(s.get_model())
        A = [v for v in range(1, N+1) if v in model]
        t2 = time.time()
        viols = separate(A, N, kmin=9, stop_first=False)
        t3 = time.time()
        log(f'  |A|={len(A)} viols={len(viols)} sep={t3-t2:.2f}s' + (f' first={viols[0]}' if viols else ''))
        if not viols:
            s.delete()
            return A, added
        newc = 0
        for v in viols:
            if v not in seen:
                seen.add(v)
                cuts.append(v)
                st['cuts'].append(v)
                s.add_clause([-int(x) for x in v])
                newc += 1
        added += newc
        log(f'  added {newc} new cuts')
        if newc == 0:
            raise RuntimeError('only known violations returned')
        save_state(st)
        it += 1

def check_witness_quick(A, N, st):
    """Full feasibility check: avoids all k<=8 clauses and k>=9 separation."""
    S = set(A)
    for e in st['allk8']:
        if max(e) <= N and set(e) <= S:
            return False, ('k<=8', e)
    viols = separate(A, N, kmin=9, stop_first=True)
    if viols:
        return False, ('k>=9', viols[0])
    return True, None

def main():
    start_N = int(sys.argv[1]) if len(sys.argv) > 1 else 75
    end_N = int(sys.argv[2]) if len(sys.argv) > 2 else 85
    st = load_state()
    log(f'=== start {start_N}..{end_N}; allk8={len(st["allk8"])} cuts={len(st["cuts"])} ===')
    # f(74)=55 from published frontier; for resume use stored results
    f_prev = 55
    witness_prev = None
    prev_key0 = str(start_N - 1)
    if prev_key0 in st['results']:
        f_prev = st['results'][prev_key0]['f']
        witness_prev = st['results'][prev_key0]['witness']
        log(f'initialized from stored {prev_key0}: f={f_prev}')
    for N in range(start_N, end_N+1):
        key = str(N)
        if key in st['results']:
            row = st['results'][key]
            f_prev = row['f']
            witness_prev = row['witness']
            log(f'N={N} already in state: f={f_prev}')
            continue
        # Determine previous f and witness (for N=75, f_prev=55 is f(74), witness_prev unknown)
        if N > start_N:
            prev_key = str(N-1)
            if prev_key in st['results']:
                f_prev = st['results'][prev_key]['f']
                witness_prev = st['results'][prev_key]['witness']
        # For N=75: f_prev=55 (f(74)); need witness at 55 to carry if no increment.
        if N == 75 and witness_prev is None:
            log(f'N=75 finding feasible witness of size 55 with clauses max<=75')
            A55 = find_feasible(75, 55, st)
            if A55 is None:
                raise RuntimeError('f(75)>=55 should be feasible')
            ok, bad = check_witness_quick(A55, 75, st)
            if not ok:
                raise RuntimeError(f'witness 75 bad {bad}')
            witness_prev = A55
            st['results']['75_witness55'] = {'f':len(A55),'witness':A55}
            save_state(st)
            log(f'N=75 witness55 found size={len(A55)}')
        K = f_prev + 1
        t0 = time.time()
        A, added = test_upper(N, K, st)
        if A is None:
            fN = f_prev
            if witness_prev is None:
                F = find_feasible(N, fN, st)
                if F is None:
                    raise RuntimeError('inconsistency')
                witnessN = F
            else:
                witnessN = witness_prev
            ok, bad = check_witness_quick(witnessN, N, st)
            if not ok:
                raise RuntimeError(f'carried witness bad N={N}: {bad}')
            log(f'N={N} RESULT f={fN} (UNSAT at K={K}) added={added} time={time.time()-t0:.1f}s')
        else:
            fN = len(A)
            if fN != K:
                log(f'WARNING N={N} feasible model size {fN} != K {K}')
            witnessN = A
            ok, bad = check_witness_quick(witnessN, N, st)
            if not ok:
                raise RuntimeError(f'increment witness bad N={N}: {bad}')
            log(f'N={N} RESULT f={fN} (feasible at K={K}) added={added} time={time.time()-t0:.1f}s')
        st['results'][key] = {'f': fN, 'witness': witnessN, 'K_tested': K,
                              'increment': bool(A is not None), 'added_cuts': added,
                              'cuts_total': len(st['cuts']), 'time_s': round(time.time()-t0,1)}
        f_prev = fN
        witness_prev = witnessN
        save_state(st)
    log('=== done ===')

if __name__ == '__main__':
    main()
