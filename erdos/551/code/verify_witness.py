#!/usr/bin/env python3
"""Second, independent verifier for lower-bound witnesses of R(C_k,K_n) > N.

Deliberately uses a different algorithm from code/ramsey.py:

  * C_k: for every k-subset S of vertices, every cyclic ordering of S
    (a Hamiltonian cycle on S) is tried -- no DFS, no shared helper.
  * alpha < n: for every n-subset, every pair is checked for a non-edge
    (an independent set) -- the K_n of the complement.

Also re-derives the canonical graph text and checks the recorded SHA-256.

Usage: python3 verify_witness.py witness.json
"""

import hashlib
import itertools
import json
import sys


def has_ck_bruteforce(N, adj, k):
    for sub in itertools.combinations(range(N), k):
        first = sub[0]
        for perm in itertools.permutations(sub):
            if perm[0] != first:
                continue  # the start is the minimum vertex: one rotation only
            if all(adj[perm[i]][perm[(i + 1) % k]] for i in range(k)):
                return list(perm)
    return None


def has_indep_bruteforce(N, adj, n):
    for sub in itertools.combinations(range(N), n):
        ok = True
        for a in range(n):
            for b in range(a + 1, n):
                if adj[sub[a]][sub[b]]:
                    ok = False
                    break
            if not ok:
                break
        if ok:
            return list(sub)
    return None


def main(path):
    rec = json.load(open(path))
    N, k, n = rec["N"], rec["k"], rec["n"]
    edges = [tuple(e) for e in rec["edges"]]
    adj = [[False] * N for _ in range(N)]
    for a, b in edges:
        if not (0 <= a < b < N):
            raise SystemExit(f"bad edge {(a, b)}")
        adj[a][b] = adj[b][a] = True
    cyc = has_ck_bruteforce(N, adj, k)
    ind = has_indep_bruteforce(N, adj, n)
    text = f"N={N} k={k} n={n} edges=" + json.dumps(
        sorted(edges), separators=(",", ":"))
    digest = hashlib.sha256(text.encode("ascii")).hexdigest()
    out = {
        "N": N, "k": k, "n": n,
        f"has_C{k}": cyc,
        f"has_indep_{n}": ind,
        "ok": cyc is None and ind is None,
        "canonical_matches": text == rec["canonical"],
        "sha256_matches": digest == rec["sha256"],
    }
    print(json.dumps(out, indent=2))
    if not (out["ok"] and out["canonical_matches"] and out["sha256_matches"]):
        raise SystemExit("INDEPENDENT VERIFICATION FAILED")
    print("INDEPENDENT VERIFICATION OK")


if __name__ == "__main__":
    main(sys.argv[1])
