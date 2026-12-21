#!/usr/bin/env python3
"""Exact search for a covering system with distinct odd moduli > 1 (Erdos #7).

A covering system is a finite family of residue classes a_i (mod m_i) whose
union is all of Z.  Erdos #7 asks whether all m_i can be odd and > 1.

Everything is exact integer arithmetic.  The search is exhaustive only up to
the explicit bounds passed on the command line; this program never claims
impossibility beyond those bounds.
"""

from fractions import Fraction
from math import gcd
import itertools
import json
import sys
import time

# ---------------------------------------------------------------- exact helpers

def lcm(a, b):
    return a // gcd(a, b) * b


def lcm_list(ms):
    L = 1
    for m in ms:
        L = lcm(L, m)
    return L


def is_odd_gt_one(ms):
    return all(m > 1 and m % 2 == 1 for m in ms) and len(set(ms)) == len(ms)


# ------------------------------------------- critical (inclusion-minimal) sets

def enumerate_critical_sets(M, K=10**9, Lmax=None):
    """Inclusion-minimal sets S of distinct odd moduli in [3, M] with
    sum_{m in S} 1/m >= 1, |S| <= K and lcm(S) <= Lmax.

    Monotonicity: if S admits a covering, every superset of S admits one
    (keep the residues of S and choose anything for the extra moduli).
    Every set with sum >= 1 contains such a minimal subset, so checking all
    critical sets is exhaustive for the bounded family.
    """
    mods = list(range(3, M + 1, 2))
    out = []

    def dfs(start, chosen, s, L):
        if s >= 1:
            out.append((tuple(chosen), s, L))
            return
        if len(chosen) >= K:
            return
        for j in range(start, len(mods)):
            m = mods[j]
            L2 = lcm(L, m)
            if Lmax is not None and L2 > Lmax:
                continue
            dfs(j + 1, chosen + [m], s + Fraction(1, m), L2)

    dfs(0, [], Fraction(0), 1)
    return out


# ------------------------------------------------------------- exact solver

class CoverSolver:
    """Exact backtracking for one modulus set.

    State: uncovered residues U (bitset over Z/L, L = lcm(moduli)) and the
    set of moduli not assigned yet.  Branching on the lowest uncovered
    residue r is complete: in any solution r is covered by some modulus m,
    and then a_m = r mod m.
    """

    def __init__(self, moduli, node_limit=None, deadline=None):
        self.moduli = tuple(sorted(moduli))
        self.L = lcm_list(self.moduli)
        self.full = (1 << self.L) - 1
        self.base = {m: self.full // ((1 << m) - 1) for m in self.moduli}
        self.capacity = {m: self.L // m for m in self.moduli}
        self.node_limit = node_limit
        self.deadline = deadline
        self.nodes = 0
        self.timed_out = False
        self.fail_cache = {}

    def class_mask(self, m, r):
        return (self.base[m] << (r % m)) & self.full

    def pairwise_coprime(self):
        ms = self.moduli
        for i in range(len(ms)):
            for j in range(i + 1, len(ms)):
                if gcd(ms[i], ms[j]) != 1:
                    return False
        return True

    def solve(self):
        # Exact coverings with distinct moduli do not exist (Mirsky-Newman),
        # and a covering with sum 1/m == 1 would be exact.
        if sum(Fraction(1, m) for m in self.moduli) == 1:
            return None
        # Pairwise coprime moduli: for any residues the uncovered set has
        # density prod(1 - 1/m) > 0.
        if self.pairwise_coprime():
            return None
        return self._dfs(self.full, frozenset(self.moduli), {})

    def _dfs(self, U, rem, assign):
        if U == 0:
            return dict(assign)
        if self.node_limit is not None and self.nodes >= self.node_limit:
            self.timed_out = True
            return None
        if self.deadline is not None and (self.nodes & 255) == 0 and time.time() > self.deadline:
            self.timed_out = True
            return None
        self.nodes += 1
        use_cache = self.L <= 200000
        if use_cache:
            key = (U, rem)
            if key in self.fail_cache:
                return None
        r = (U & -U).bit_length() - 1  # lowest uncovered residue
        branches = []
        for m in rem:
            gain = (U & self.class_mask(m, r)).bit_count()
            branches.append((-gain, m))
        branches.sort()
        for _, m in branches:
            U2 = U & ~self.class_mask(m, r)
            rem2 = rem - {m}
            cap = 0
            for mm in rem2:
                cap += self.capacity[mm]
            if U2.bit_count() > cap:  # density prune
                continue
            assign[m] = r % m
            res = self._dfs(U2, rem2, assign)
            del assign[m]
            if res is not None:
                return res
            if self.timed_out:
                return None
        if use_cache:
            self.fail_cache[key] = True
        return None


# --------------------------------------------------------------- verification

def verify_cover(moduli, assign, L_max=10**8):
    """Exhaustive check that the classes cover every residue mod lcm(moduli)."""
    moduli = list(moduli)
    if len(set(moduli)) != len(moduli):
        return False, "moduli not distinct"
    if set(assign) != set(moduli):
        return False, "assignment keys differ from moduli"
    L = lcm_list(moduli)
    if L > L_max:
        return False, f"lcm {L} exceeds verification cap {L_max}"
    full = (1 << L) - 1
    U = full
    for m in moduli:
        a = assign[m]
        if not (0 <= a < m):
            return False, f"residue {a} out of range for m={m}"
        base = full // ((1 << m) - 1)
        U &= ~((base << a) & full)
    if U != 0:
        r = (U & -U).bit_length() - 1
        return False, f"residue {r} mod {L} not covered"
    return True, f"covers all {L} residues mod {L}"


def verify_cover_slow(moduli, assign, L_max=10**6):
    """Independent per-residue check (no bitsets)."""
    L = lcm_list(moduli)
    if L > L_max:
        return None, f"lcm {L} too large for slow check"
    for r in range(L):
        if not any(r % m == assign[m] for m in moduli):
            return False, f"residue {r} not covered"
    return True, f"all {L} residues covered"


def brute_force(moduli, combo_limit=2 * 10**6):
    """Independent exhaustive enumeration of all residue assignments."""
    moduli = list(moduli)
    P = 1
    for m in moduli:
        P *= m
    if P > combo_limit:
        return None, f"product {P} too large"
    L = lcm_list(moduli)
    if L > 10**6:
        return None, f"lcm {L} too large"
    full = (1 << L) - 1
    bases = {m: full // ((1 << m) - 1) for m in moduli}
    for combo in itertools.product(*[range(m) for m in moduli]):
        U = full
        for m, a in zip(moduli, combo):
            U &= ~((bases[m] << a) & full)
        if U == 0:
            return dict(zip(moduli, combo)), P
    return None, P


# ------------------------------------------------------------------- selftest

def selftest():
    checks = []

    def check(name, cond, detail=""):
        checks.append({"check": name, "ok": bool(cond), "detail": str(detail)})
        if not cond:
            print(f"FAIL {name}: {detail}")

    # 1) known even covering system must be found and verified
    S = [2, 3, 4, 6, 12]
    sol = CoverSolver(S).solve()
    check("known_even_covering_sat", sol is not None, sol)
    if sol:
        ok, why = verify_cover(S, sol)
        check("known_even_covering_verified", ok, why)
        ok2, why2 = verify_cover_slow(S, sol)
        check("known_even_covering_verified_slow", ok2, why2)

    # 2) explicit classical witness
    W = {2: 0, 3: 0, 4: 1, 6: 5, 12: 7}
    ok, why = verify_cover(list(W), W)
    check("classical_witness_verified", ok, why)
    ok2, why2 = verify_cover_slow(list(W), W)
    check("classical_witness_verified_slow", ok2, why2)

    # 3) solver verdict == brute force verdict on small sets
    for S in ([3, 5], [3, 7], [3, 9], [3, 5, 7], [3, 5, 7, 9],
              [2, 3, 4, 6, 12], [5, 7, 9, 11], [3, 7, 11, 21]):
        bf, P = brute_force(S)
        sv = CoverSolver(S).solve()
        agree = (bf is None) == (sv is None)
        check(f"solver_vs_bruteforce_{S}", agree, f"brute={bf} solver={sv} product={P}")
        if sv is not None:
            ok, why = verify_cover(S, sv)
            check(f"solver_witness_verified_{S}", ok, why)

    # 4) odd-only witness must be rejected by is_odd_gt_one
    check("odd_gt_one_true", is_odd_gt_one([3, 5, 7]))
    check("odd_gt_one_false_even", not is_odd_gt_one([3, 4]))
    check("odd_gt_one_false_repeat", not is_odd_gt_one([3, 3]))

    # 5) minimal critical set count sanity
    crit = enumerate_critical_sets(21)
    minsize = min(len(S) for S, _, _ in crit)
    check("critical_min_size_7", minsize == 7, minsize)

    nfail = sum(1 for c in checks if not c["ok"])
    print(json.dumps({"selftest_checks": len(checks), "failures": nfail}, indent=2))
    return 0 if nfail == 0 else 1


# ----------------------------------------------------------------------- CLI

def cmd_critical(args):
    M = int(args.get("M", 21))
    K = int(args.get("K", 10**9))
    Lmax = int(args["Lmax"]) if "Lmax" in args else None
    crit = enumerate_critical_sets(M, K, Lmax)
    if int(args.get('min_k', 0)):
        crit = [t for t in crit if len(t[0]) >= int(args['min_k'])]
    sizes = {}
    for S, s, L in crit:
        sizes[len(S)] = sizes.get(len(S), 0) + 1
    print(json.dumps({
        "M": M, "K": K, "Lmax": Lmax,
        "count": len(crit),
        "by_size": dict(sorted(sizes.items())),
        "min_size": min((len(S) for S, _, _ in crit), default=None),
        "max_lcm": max((L for _, _, L in crit), default=None),
    }, indent=2, default=str))


def cmd_search(args):
    M = int(args.get("M", 21))
    K = int(args.get("K", 10**9))
    Lmax = int(args["Lmax"]) if "Lmax" in args else None
    node_limit = int(args.get("nodes", 200000))
    per_set_seconds = float(args.get("time", 20))
    out = args.get("out")
    crit = enumerate_critical_sets(M, K, Lmax)
    rows = []
    n_unsat = n_sat = n_timeout = 0
    total_nodes = 0
    t0 = time.time()
    witness = None
    for idx, (S, s, L) in enumerate(crit):
        solver = CoverSolver(S, node_limit=node_limit,
                             deadline=time.time() + per_set_seconds)
        sol = solver.solve()
        total_nodes += solver.nodes
        if sol is not None:
            ok, why = verify_cover(S, sol)
            if not ok:
                raise SystemExit(f"BUG: unverified witness {S} {sol}: {why}")
            n_sat += 1
            witness = {"moduli": list(S), "residues": sol, "sum": str(s), "lcm": L,
                       "verified": why}
            status = "SAT"
        elif solver.timed_out:
            n_timeout += 1
            status = "TIMEOUT"
        else:
            n_unsat += 1
            status = "UNSAT"
        rows.append({"moduli": list(S), "sum": str(s), "lcm": L,
                     "nodes": solver.nodes, "status": status})
        if witness:
            break
    elapsed = time.time() - t0
    summary = {
        "M": M, "K": K, "Lmax": Lmax, "node_limit": node_limit,
        "per_set_seconds": per_set_seconds,
        "sets": len(rows), "unsat": n_unsat, "sat": n_sat,
        "timeout": n_timeout, "total_nodes": total_nodes,
        "elapsed_s": round(elapsed, 2),
        "witness": witness,
    }
    print(json.dumps(summary, indent=2))
    if out:
        with open(out, "w") as f:
            for row in rows:
                f.write(json.dumps(row) + "\n")
    return 0


def main(argv):
    if len(argv) < 2:
        print("usage: oddcover.py selftest | critical | search  [--key value ...]")
        return 2
    cmd = argv[1]
    args = {}
    rest = argv[2:]
    for i in range(0, len(rest) - 1, 2):
        args[rest[i].lstrip("-")] = rest[i + 1]
    if cmd == "selftest":
        return selftest()
    if cmd == "critical":
        cmd_critical(args)
        return 0
    if cmd == "search":
        return cmd_search(args)
    print(f"unknown command {cmd}")
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
