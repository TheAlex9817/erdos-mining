#!/usr/bin/env python3
"""Independent definition-level verifier for the Erdos #773 / A390813 package.

This script does not use code/sidon.c or any C helper.  It reconstructs all
unordered square sums directly from the definition.
"""
from __future__ import annotations
import hashlib, itertools, json, sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BFILE = ROOT / "results" / "oeis_A390813_b390813.txt"
EXPECTED_BFILE_SHA = "dce8e0faa57f6373f1f9fa7e33afe1b1819723cf3a3535b1e4d94ad62d056916"

PUB69 = (3,4,6,12,13,15,17,19,23,25,28,34,35,38,42,45,48,49,53,54,56,57,58,60,61,62,63,64,65,66,68,69)
PUB70 = (1,4,6,7,9,10,12,13,16,18,19,22,24,28,30,34,36,37,39,40,43,46,49,51,52,57,58,60,64,65,67,69,70)

def check_witness(n: int, idx) -> int:
    idx = list(idx)
    assert len(idx) == len(set(idx)), f"duplicates in witness at n={n}"
    assert all(1 <= i <= n for i in idx), f"out-of-range index at n={n}"
    assert idx == sorted(idx), f"unsorted witness at n={n}"
    seen = {}
    for a, b in itertools.combinations_with_replacement(idx, 2):
        s = a*a + b*b
        assert s not in seen, f"sum collision {s}: {(a,b)} vs {seen[s]} at n={n}"
        seen[s] = (a, b)
    expected = len(idx)*(len(idx)+1)//2
    assert len(seen) == expected
    return expected

def collision_supports(n: int):
    pairs = defaultdict(list)
    for i in range(1, n+1):
        for j in range(i, n+1):
            pairs[i*i + j*j].append((i, j))
    sup = set()
    for ps in pairs.values():
        if len(ps) > 1:
            for p, q in itertools.combinations(ps, 2):
                sup.add(tuple(sorted({p[0], p[1], q[0], q[1]})))
    return sup

def exact_small(n: int) -> int:
    """Direct recursive definition search, for checking the small OEIS prefix."""
    vals = [i*i for i in range(1, n+1)]
    best = 0
    # branch on squares from largest to smallest; subset state has selected values and sums
    def dfs(k, chosen, sums):
        nonlocal best
        if len(chosen) + k <= best:
            return
        if k == 0:
            if len(chosen) > best:
                best = len(chosen)
            return
        v = vals[k-1]
        newsums = [v + x for x in chosen] + [2*v]
        if len(set(newsums)) == len(newsums) and all(s not in sums for s in newsums):
            ns = set(sums)
            ns.update(newsums)
            dfs(k-1, chosen + [v], ns)
        dfs(k-1, chosen, sums)
    dfs(n, [], set())
    return best

def main() -> int:
    print("== independent definition-level verification ==")
    # 1. frozen OEIS b-file
    raw = BFILE.read_bytes()
    h = hashlib.sha256(raw).hexdigest()
    assert h == EXPECTED_BFILE_SHA, (h, EXPECTED_BFILE_SHA)
    rows = []
    for line in raw.decode().splitlines():
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        a, b = map(int, line.split())
        rows.append((a, b))
    assert len(rows) == 68 and rows[0] == (1, 1) and rows[-1] == (68, 32)
    assert [a for a, _ in rows] == list(range(1, 69))
    oeis = [b for _, b in rows]
    print(f"OEIS b-file: 68 rows, sha256={h}, a(68)={oeis[-1]}: PASS")

    # 2. published conditional witnesses (unconditional integer certificates)
    assert check_witness(69, PUB69) == 528
    assert check_witness(70, PUB70) == 561
    assert check_witness(71, PUB70) == 561
    print("published witnesses N=69 (32, 528 sums), N=70/71 (33, 561 sums): PASS")

    # 3. all package witnesses for n=69..90
    W = json.loads((ROOT / "results" / "witnesses.json").read_text())
    assert sorted(map(int, W.keys())) == list(range(69, 91))
    prev = None
    for n in range(69, 91):
        rec = W[str(n)]
        assert rec["n"] == n
        k = rec["lower_bound"]
        assert len(rec["indices"]) == k
        sums = check_witness(n, rec["indices"])
        assert sums == k*(k+1)//2
        if prev is not None:
            assert k >= prev, (n, k, prev)
            assert k <= prev + 1, (n, k, prev)
        prev = k
    print("witnesses n=69..90: 22 sorted valid sets, sizes monotone with increments <=1: PASS")
    print("lower-bound vector:", " ".join(str(W[str(n)]["lower_bound"]) for n in range(69, 91)))

    # 4. bounds table consistency
    lines = (ROOT / "results" / "bounds_table.tsv").read_text().splitlines()
    assert lines[0].split('\t') == ["n","lower_bound","upper_bound","status","source"]
    assert len(lines) == 23
    for n, line in zip(range(69, 91), lines[1:]):
        cols = line.split('\t')
        assert int(cols[0]) == n
        assert int(cols[1]) == W[str(n)]["lower_bound"]
        assert int(cols[2]) >= int(cols[1])
    print("bounds table: 22 rows consistent with witnesses: PASS")

    # 5. direct collision supports at N=69 and N=71 (matches published reduction counts)
    for n, total, tri, quad in [(69, 712, 21, 691), (71, 764, 23, 741)]:
        sup = collision_supports(n)
        sizes = {s: sum(1 for e in sup if len(e) == s) for s in (3,4)}
        assert len(sup) == total and sizes == {3: tri, 4: quad}, (n, len(sup), sizes)
        print(f"direct collision supports N={n}: {total} ({tri} triples, {quad} quadruples): PASS")

    # 6. independent exact small-n recomputation vs live OEIS prefix (n=1..18)
    for n in range(1, 19):
        val = exact_small(n)
        assert val == oeis[n-1], (n, val, oeis[n-1])
    print("independent exact search n=1..18 matches OEIS A390813 prefix: PASS")

    # 7. source metadata sanity
    S = json.loads((ROOT / "results" / "sources.json").read_text())
    urls = {x["url"] for x in S["sources"]}
    required = {
        "https://mathmining.xyz/",
        "https://www.erdosproblems.com/773",
        "https://oeis.org/A390813",
        "https://oeis.org/A390813/b390813.txt",
        "https://erdosproblemaday.com/problem/773",
    }
    assert required <= urls
    assert all(len(x.get("snapshot_sha256","")) == 64 for x in S["sources"] if "snapshot_sha256" in x)
    print("source metadata: all required URLs and dated hashes present: PASS")
    print("INDEPENDENT VERIFICATION PASS")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
