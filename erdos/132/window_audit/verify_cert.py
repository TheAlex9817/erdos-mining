#!/usr/bin/env python3
"""verify_cert.py -- independent exact verifier for lens audit certificates.

Usage:
    python3 verify_cert.py <cases.txt> <certificate.txt>

The certificate (schema in README.md) is a depth-first transcript of the
exact interval branch and bound of ../window_close/lensc3.c: every visited
box is written with its exact bounds and either SPLIT (internal node) or the
reason that closed it.  This verifier rebuilds the tree from the root and,
for every closed box, re-checks the mathematical argument of the claimed
reason in exact integer arithmetic (D = 2^60 fixed point, Python big
integers, no floating point, no tolerance).

ACCEPT means: the transcript is a complete cover of the search space whose
leaves are all closed by valid arguments, so no box can contain a
configuration and there is no survivor.

Exit code 0 = ACCEPT, 1 = REJECT (the message says where and why).
"""
import sys
import time
from itertools import combinations
from math import isqrt

D = 1 << 60                      # fixed point denominator, as in the engine
PRUNE_REASONS = {"LENS", "COUNT", "CSUM", "RANGE", "UNIT", "HP", "DZERO",
                 "DUNIT", "POSS", "MATCH", "CLIQUE2", "COMMON", "K4", "TRI"}

# ---------------------------------------------------------------------------
# Exact fixed point interval arithmetic (D = 2^60).
# An interval (lo, hi) denotes the set of reals [lo/D, hi/D]; every operation
# rounds the lower endpoint down and the upper endpoint up, so the interval
# always contains the exact result (outward rounding).  Python integers are
# unbounded, so nothing here can overflow.
# ---------------------------------------------------------------------------

def fdiv(a, b):                  # b > 0, floor
    return a // b

def cdiv(a, b):                 # b > 0, ceil
    return -((-a) // b)

def iadd(a, b):
    return (a[0] + b[0], a[1] + b[1])

def isub(a, b):
    return (a[0] - b[1], a[1] - b[0])

def isq(a):
    if a[0] >= 0:
        return (fdiv(a[0] * a[0], D), cdiv(a[1] * a[1], D))
    if a[1] <= 0:
        return (fdiv(a[1] * a[1], D), cdiv(a[0] * a[0], D))
    return (0, cdiv(max(a[0] * a[0], a[1] * a[1]), D))

def ihalf(a):
    return (fdiv(a[0], 2), cdiv(a[1], 2))

def isqrt_lo(a):
    return isqrt(max(a[0], 0) * D)

def isqrt_hi(a):
    v = max(a[1], 0) * D
    h = isqrt(v)
    return h if h * h == v else h + 1

def isq_rt(a):
    return (isqrt_lo(a), isqrt_hi(a))

def dist2iv(x1, y1, x2, y2):
    return iadd(isq(isub(x1, x2)), isq(isub(y1, y2)))

# ---------------------------------------------------------------------------
# A case: the 8 lens items (i, j, s) plus the case constants.  The class
# intervals u_t are the search variables, a box is a tuple of nc intervals.
# ---------------------------------------------------------------------------

class CaseCheck:
    def __init__(self, items, target, nc, forbid, extra):
        self.items = list(items)
        self.target = list(target)
        self.nc = nc
        self.forbid = forbid
        self.extra = extra
        self.n = len(items)
        self.V = 2 + self.n
        self.nA = [0] * nc
        self.nB = [0] * nc
        for (i, j, s) in items:
            self.nA[i] += 1
            self.nB[j] += 1
        # cnt[t] = pair budget of class t not already used by A/P or B/P pairs
        self.cnt = [target[t] - self.nA[t] - self.nB[t] for t in range(nc)]
        self.ncls = nc
        if extra >= 0:
            self.cnt.append(extra)
            self.ncls = nc + 1
        self._box = None
        self._cache = None

    # -- lens geometry: P = (x, s*h), x = (u_i - u_j + 1)/2, h^2 = u_i - x^2 --
    def _geom(self, box):
        if self._box == box:
            return self._cache
        U = box
        h2s = []
        px = [(0, 0), (D, D)]
        py = [(0, 0), (0, 0)]
        for (i, j, s) in self.items:
            x = ihalf(iadd(isub(U[i], U[j]), (D, D)))
            h2 = isub(U[i], isq(x))
            h2s.append(h2)
            h = isq_rt((max(h2[0], 0), h2[1]))
            px.append(x)
            py.append(h if s > 0 else (-h[1], -h[0]))
        self._box = box
        self._cache = (px, py, h2s)
        return self._cache

    # -- all pairs (a,b), a<b, a,b != AB, with poss set and distance sqrt interval
    def _pairs(self, box):
        px, py, _ = self._geom(box)
        Uall = list(box) + ([(D, D)] if self.extra >= 0 else [])
        out = {}
        order = []
        for a in range(self.V):
            for b in range(a + 1, self.V):
                if a == 0 and b == 1:
                    continue
                d2 = dist2iv(px[a], py[a], px[b], py[b])
                poss = tuple(q for q in range(self.ncls)
                             if d2[0] <= Uall[q][1] and Uall[q][0] <= d2[1])
                out[(a, b)] = (d2, poss, (isqrt_lo(d2), isqrt_hi(d2)))
                order.append((a, b))
        return out, order

    def _ab_poss(self, box):
        Uall = list(box) + ([(D, D)] if self.extra >= 0 else [])
        return tuple(q for q in range(self.ncls) if Uall[q][0] <= D <= Uall[q][1])

# ---------------------------------------------------------------------------
# Combinatorial primitives, written independently of the C code:
#  - matching_feasible: max-flow (Edmonds-Karp) assigning every lens-lens
#    pair to one allowed class, class q used exactly cnt[q] times;
#  - has_clique: bitmask k-clique search;
# ---------------------------------------------------------------------------

def matching_feasible(poss_list, caps, ncls):
    npairs = len(poss_list)
    S = 0
    T = npairs + ncls + 1
    N = T + 1
    cap = {}
    adj = [[] for _ in range(N)]

    def add(u, v, c):
        adj[u].append(v)
        adj[v].append(u)
        cap[(u, v)] = cap.get((u, v), 0) + c
        cap.setdefault((v, u), 0)

    for p in range(npairs):
        add(S, 1 + p, 1)
        for q in poss_list[p]:
            add(1 + p, 1 + npairs + q, 1)
    for q in range(ncls):
        add(1 + npairs + q, T, max(caps[q], 0))
    flow = 0
    while True:
        prev = [-1] * N
        prev[S] = S
        queue = [S]
        while queue and prev[T] < 0:
            u = queue.pop(0)
            for v in adj[u]:
                if prev[v] < 0 and cap.get((u, v), 0) > 0:
                    prev[v] = u
                    queue.append(v)
        if prev[T] < 0:
            break
        v = T
        while v != S:
            u = prev[v]
            cap[(u, v)] -= 1
            cap[(v, u)] += 1
            v = u
        flow += 1
    return flow == npairs

def has_clique(adj, k):
    V = len(adj)

    def rec(cand, need):
        if need <= 0:
            return True
        while cand:
            v = (cand & -cand).bit_length() - 1
            cand &= cand - 1
            if (cand & adj[v]).bit_count() < need - 1:
                continue
            if rec(cand & adj[v], need - 1):
                return True
        return False

    return rec((1 << V) - 1, k)

# ---------------------------------------------------------------------------
# The prune predicates.  fires(cc, reason, box) is True iff the mathematical
# argument named by `reason` really closes `box`:
#  LENS    h^2 = u_i - x^2 < 0 for some item: no real point P with
#          |PA|^2 = u_i, |PB|^2 = u_j exists.
#  COUNT   cnt[t] < 0: more A/P or B/P pairs of class t than the target.
#  CSUM    sum cnt != C(n,2): the lens-lens pairs cannot fill the budgets.
#  RANGE   a class interval meets [0,D] or [D,inf): class values are in (0,1).
#  UNIT    forbid_unit and a class interval reaches the diameter, which is AB.
#  HP      Hopf-Pannwitz: for a possible largest class t*, a>=2, b>=2,
#          a+b>=3, cnt<=n (see ../window/README.md 2.2).
#  DZERO   two lens points at distance 0: they would coincide.
#  DUNIT   forbid_unit and a lens pair at distance >= 1 = diameter AB.
#  POSS    a pair whose distance interval meets no class interval.
#  MATCH   no assignment of the lens-lens pairs to classes with the budgets.
#  CLIQUE2 six points whose pairwise distances all lie in two fixed classes:
#          impossible by the two-distance lemma (twodist.py).
#  COMMON  a class where an edge has > 2 common neighbours: three points at
#          equal distance from both ends of a unit segment lie on two circles,
#          whose intersection has at most 2 points.
#  K4      a class where four points are pairwise equidistant: impossible in
#          the plane (max equidistant set is 3).
#  TRI     triangle inequality: min |ab| > max |ac| + max |bc|.
# ---------------------------------------------------------------------------

def fires(cc, reason, box):
    nc, n, V, U = cc.nc, cc.n, cc.V, box
    if reason == "COUNT":
        return any(c < 0 for c in cc.cnt[:nc])
    if reason == "CSUM":
        return sum(cc.cnt) != n * (n - 1) // 2
    if reason == "RANGE":
        return any(U[t][1] <= 0 or U[t][0] >= D for t in range(nc))
    if reason == "UNIT":
        return bool(cc.forbid) and any(U[t][0] >= D for t in range(nc))
    if reason == "HP":
        if not cc.forbid:
            return False
        any_ok = False
        for t in range(nc):
            if any(s != t and U[t][1] < U[s][0] for s in range(nc)):
                continue
            if (cc.nA[t] >= 2 and cc.nB[t] >= 2
                    and cc.cnt[t] <= n and cc.nA[t] + cc.nB[t] >= 3):
                any_ok = True
        return not any_ok
    px, py, h2s = cc._geom(box)
    if any(h2[1] < 0 for h2 in h2s):
        return reason == "LENS"           # box empty; only LENS is accepted
    if reason == "LENS":
        return False
    pairs, order = cc._pairs(box)
    if reason == "DZERO":
        return any(b >= 2 and pairs[(a, b)][0][1] <= 0 for (a, b) in order)
    if reason == "DUNIT":
        return bool(cc.forbid) and any(
            b >= 2 and pairs[(a, b)][0][0] >= D for (a, b) in order)
    if reason == "POSS":
        return any(not pairs[(a, b)][1] for (a, b) in order)
    if reason == "MATCH":
        six = [pairs[(a, b)][1] for (a, b) in order if a >= 2]
        return not matching_feasible(six, cc.cnt, cc.ncls)
    if reason == "CLIQUE2":
        ab = cc._ab_poss(box)
        for t1 in range(cc.ncls):
            for t2 in range(t1, cc.ncls):
                adj = [0] * V
                for a in range(V):
                    for b in range(a + 1, V):
                        poss = ab if (a, b) == (0, 1) else pairs[(a, b)][1]
                        if poss and all(q == t1 or q == t2 for q in poss):
                            adj[a] |= 1 << b
                            adj[b] |= 1 << a
                if has_clique(adj, 6):
                    return True
        return False
    if reason in ("COMMON", "K4"):
        for q in range(cc.ncls):
            adj = [set() for _ in range(V)]
            for (a, b) in order:
                if pairs[(a, b)][1] == (q,):
                    adj[a].add(b)
                    adj[b].add(a)
            for a in range(V):
                for b in range(a + 1, V):
                    if b not in adj[a]:
                        continue
                    common = adj[a] & adj[b]
                    if reason == "COMMON" and len(common) > 2:
                        return True
                    if reason == "K4" and len(common) <= 2:
                        cl = [c for c in common if c > b]
                        for c, d in combinations(cl, 2):
                            if d in adj[c]:
                                return True
        return False
    if reason == "TRI":
        def sq(a, b):
            return (D, D) if (a, b) == (0, 1) else pairs[(a, b)][2]
        for a, b, c in combinations(range(V), 3):
            ab, ac, bc = sq(a, b), sq(a, c), sq(b, c)
            if (ab[0] > ac[1] + bc[1]
                    or ac[0] > ab[1] + bc[1]
                    or bc[0] > ab[1] + ac[1]):
                return True
        return False
    raise ValueError("unknown reason: " + reason)

# ---------------------------------------------------------------------------
# Replaying the certificate
# ---------------------------------------------------------------------------

class Reject(Exception):
    pass

def fail(msg):
    raise Reject(msg)

def fmt_box(box):
    return "[" + ";".join(f"{lo:016x},{hi:016x}" for lo, hi in box) + "]"

def parse_cases(path):
    cases = []
    for line in open(path):
        v = [int(x) for x in line.split()]
        if not v:
            continue
        if len(v) % 3:
            fail("cases file: line length is not a multiple of 3")
        cases.append([tuple(v[3 * t:3 * t + 3]) for t in range(len(v) // 3)])
    return cases

def parse_header(line):
    parts = line.split()
    if parts[:2] != ["#CERT", "v1"]:
        fail("certificate: missing '#CERT v1' header")
    kv = {}
    for p in parts[2:]:
        k, _, v = p.partition("=")
        kv[k] = v
    nc = int(kv["nc"])
    n = int(kv["n"])
    target = [int(x) for x in kv["target"].split(",")]
    return (nc, n, target, int(kv["cap"]), int(kv["eps"]),
            int(kv["forbid"]), int(kv["extra"]))

def verify(cases_path, cert_path):
    cases = parse_cases(cases_path)
    it = iter(open(cert_path))
    try:
        header = next(it)
    except StopIteration:
        fail("empty certificate")
    nc, n, target, cap, eps_bits, forbid, extra = parse_header(header)
    if len(target) != nc:
        fail("header: target length != nc")
    eps = D >> eps_bits
    counts = {}
    total_nodes = 0
    done = 0
    while True:
        try:
            line = next(it)
        except StopIteration:
            break
        parts = line.split()
        if not parts:
            continue
        if parts[0] != "CASE":
            fail(f"expected CASE record, got '{parts[0]}'")
        ci = int(parts[1])
        if ci != done:
            fail(f"case index {ci} != expected {done}")
        items = [(int(parts[2 + 3 * t]), int(parts[3 + 3 * t]), int(parts[4 + 3 * t]))
                 for t in range((len(parts) - 2) // 3)]
        if items != cases[ci]:
            fail(f"case {ci}: items differ from the cases file")
        cc = CaseCheck(items, target, nc, forbid, extra)
        stack = [tuple((0, D) for _ in range(nc))]
        nodes = 0
        while True:
            try:
                line = next(it)
            except StopIteration:
                fail(f"case {ci}: unexpected end of certificate")
            parts = line.split()
            if not parts:
                continue
            if parts[0] == "END":
                kv = dict(p.split("=") for p in parts[2:])
                if int(parts[1]) != ci:
                    fail(f"END for case {parts[1]}, expected {ci}")
                if int(kv["nodes"]) != nodes:
                    fail(f"case {ci}: END nodes={kv['nodes']} but {nodes} boxes replayed")
                if int(kv["surv"]) != 0:
                    fail(f"case {ci}: {kv['surv']} survivor boxes")
                if int(kv["capped"]) != 0:
                    fail(f"case {ci}: capped at {kv['nodes']} nodes")
                break
            if parts[0] != "N":
                fail(f"case {ci}: expected N record, got '{parts[0]}'")
            if len(parts) != 2 * nc + 2:
                fail(f"case {ci}: malformed N record")
            box = tuple((int(parts[1 + 2 * t], 16), int(parts[2 + 2 * t], 16))
                        for t in range(nc))
            reason = parts[-1]
            if not stack:
                fail(f"case {ci}: node with empty stack (extra node)")
            exp = stack.pop()
            if box != exp:
                fail(f"case {ci}: box {fmt_box(box)} != expected {fmt_box(exp)}")
            nodes += 1
            if reason == "SPLIT":
                widths = [hi - lo for lo, hi in box]
                maxw = max(widths)
                arg = widths.index(maxw)
                if maxw <= eps:
                    fail(f"case {ci}: SPLIT of a box of width {maxw} <= eps")
                lo, hi = box[arg]
                mid = (lo + hi) // 2
                if not (lo < mid < hi):
                    fail(f"case {ci}: degenerate split")
                b1 = list(box)
                b1[arg] = (lo, mid)
                b2 = list(box)
                b2[arg] = (mid, hi)
                stack.append(tuple(b2))
                stack.append(tuple(b1))
            elif reason in PRUNE_REASONS:
                if not fires(cc, reason, box):
                    fail(f"case {ci}: reason {reason} does not hold on box {fmt_box(box)}")
                counts[reason] = counts.get(reason, 0) + 1
            else:
                fail(f"case {ci}: leaf reason '{reason}' is not a valid prune")
        if stack:
            fail(f"case {ci}: tree incomplete, {len(stack)} boxes left open")
        total_nodes += nodes
        done += 1
    if done != len(cases):
        fail(f"certificate covers {done} cases, the cases file has {len(cases)}")
    return done, total_nodes, counts

def main():
    if len(sys.argv) != 3:
        print("usage: python3 verify_cert.py <cases.txt> <certificate.txt>", file=sys.stderr)
        return 1
    t0 = time.time()
    try:
        ncases, nodes, counts = verify(sys.argv[1], sys.argv[2])
    except Reject as e:
        print(f"REJECT: {e}")
        print(f"elapsed {time.time() - t0:.1f}s")
        return 1
    print(f"ACCEPT: {ncases} cases, {nodes} boxes, every leaf closed by a valid argument")
    print("reason counts: " + " ".join(f"{k}={v}" for k, v in sorted(counts.items())))
    print(f"elapsed {time.time() - t0:.1f}s")
    return 0

if __name__ == "__main__":
    sys.exit(main())
