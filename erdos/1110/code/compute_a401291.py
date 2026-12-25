#!/usr/bin/env python3
"""Compute A401291: maximum possible smallest part in a partition of n into
3-smooth numbers, no part dividing another.

Usage:
    python3 compute_a401291.py N [out_tsv] [out_jsonl]
"""
import sys, os, json, time

def smooth3(limit):
    res = set()
    a = 1
    while a <= limit:
        b = a
        while b <= limit:
            res.add(b)
            b *= 3
        a *= 2
    return sorted(res)

def incomparable(x, y):
    return not (y % x == 0 or x % y == 0)

def main():
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 10000
    out_tsv = sys.argv[2] if len(sys.argv) > 2 else "a_values.tsv"
    out_jsonl = sys.argv[3] if len(sys.argv) > 3 else "witnesses.jsonl"
    ALL = smooth3(N)
    t0 = time.time()
    rows = []
    with open(out_tsv, "w") as ft, open(out_jsonl, "w") as fj:
        for n in range(1, N + 1):
            sp = [p for p in ALL if p <= n]
            ans = None
            witness = None
            for m in reversed(sp):
                if m > n:
                    continue
                target = n - m
                cand = sorted(p for p in sp if p > m and p >= m and incomparable(p, m))
                L = len(cand)
                sys.setrecursionlimit(1000000)
                # DFS
                def dfs(i, rem, chosen):
                    if rem == 0:
                        return list(chosen)
                    if i >= L:
                        return None
                    if cand[i] <= rem:
                        ok = True
                        for c in chosen:
                            if not incomparable(cand[i], c):
                                ok = False
                                break
                        if ok:
                            chosen.append(cand[i])
                            r = dfs(i + 1, rem - cand[i], chosen)
                            if r is not None:
                                return r
                            chosen.pop()
                    r = dfs(i + 1, rem, chosen)
                    if r is not None:
                        return r
                    return None
                chosen = dfs(0, target, [])
                if chosen is not None:
                    witness = [m] + chosen
                    ans = m
                    break
            if ans is None:
                raise SystemExit(f"no representation for n={n}")
            rows.append((n, ans))
            ft.write(f"{n}\t{ans}\n")
            ft.flush()
            fj.write(json.dumps({"n": n, "a": ans, "witness": witness}) + "\n")
            fj.flush()
            if n % 1000 == 0 or n <= 5:
                print(f"{n} {ans} time {round(time.time()-t0,1)}", flush=True)
    print(f"DONE {N} time {round(time.time()-t0,1)}")

if __name__ == "__main__":
    main()
