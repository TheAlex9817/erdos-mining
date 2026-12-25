#!/usr/bin/env python3
"""Certified consecutive powerful pairs beyond the published OEIS b-files.

Inputs (relative to package root, or via flags):
  results/oeis_A060355_b.txt  (copy of live b060355.txt)
  results/oeis_A060859_b.txt  (copy of live b060859.txt)
  results/live_sources.json   (written by code/check_live_sources.py)

Method:
  * Rewrite each published pair as the unique canonical a^2 b^3, c^2 d^3
    with b,d squarefree, using exact factorization of the published terms.
  * For every non-square/left-square family (b,d), d>1, take the smallest
    published seed (X,Y)=(cd,ab) and advance it by the fundamental unit of
    Q(sqrt(bd)); keep steps with d|X and b|Y.
  * For every right-square family d=1 appearing in A060859, power the
    fundamental unit of Q(sqrt(b)); keep powers with b|Y.
  * Certify every emitted pair directly by a^2 b^3 + 1 = c^2 d^3,
    with b,d squarefree (trial division), and check it is absent from the
    published b-files.
"""
from __future__ import annotations

import argparse
import json
import math
import random
from collections import OrderedDict
from pathlib import Path

# -------------------- exact integer factorization (small/medium) --------------------

def is_prime(n: int) -> bool:
    if n < 2:
        return False
    small = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
    for p in small:
        if n % p == 0:
            return n == p
    d = n - 1
    s = 0
    while d % 2 == 0:
        s += 1
        d //= 2
    # deterministic bases below 2^64; extra bases for larger inputs (all
    # published terms are checked afterwards by direct certificate identities)
    for a in (2, 325, 9375, 28178, 450775, 9780504, 1795265022,
              41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97):
        if a % n == 0:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def pollard_brent(n: int) -> int:
    if n % 2 == 0:
        return 2
    if n % 3 == 0:
        return 3
    while True:
        y = random.randrange(1, n - 1)
        c = random.randrange(1, n - 1)
        m = 128
        g = r = q = 1
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                for _ in range(min(m, r - k)):
                    y = (y * y + c) % n
                    q = q * abs(x - y) % n
                g = math.gcd(q, n)
                k += m
            r *= 2
        if g == n:
            while True:
                ys = (ys * ys + c) % n
                g = math.gcd(abs(x - ys), n)
                if g > 1:
                    break
        if g != n:
            return g


def factor(n: int) -> dict[int, int]:
    fac: dict[int, int] = {}
    stack = [n]
    while stack:
        m = stack.pop()
        if m == 1:
            continue
        if is_prime(m):
            fac[m] = fac.get(m, 0) + 1
            continue
        d = pollard_brent(m)
        stack.append(d)
        stack.append(m // d)
    return fac


def canonical_from_fac(fac: dict[int, int]) -> tuple[int, int]:
    a = 1
    b = 1
    for p, e in fac.items():
        if e % 2 == 0:
            a *= p ** (e // 2)
        else:
            b *= p
            a *= p ** ((e - 3) // 2)
    return a, b


def canonical(n: int) -> tuple[int, int]:
    return canonical_from_fac(factor(n))


def is_squarefree_small(n: int) -> bool:
    if n < 1:
        return False
    d = 2
    while d * d <= n:
        if n % (d * d) == 0:
            return False
        d += 1
    return True


# -------------------- Pell recurrences --------------------

def pell_fundamental(D: int) -> tuple[int, int]:
    """Minimal positive (x,y) with x^2 - D y^2 = 1 (D nonsquare)."""
    a0 = math.isqrt(D)
    m = 0
    den = 1
    a = a0
    num1, num2 = 1, a0
    den1, den2 = 0, 1
    while True:
        p, q = num2, den2
        if p * p - D * q * q == 1:
            return p, q
        m = den * a - m
        den = (D - m * m) // den
        a = (a0 + m) // den
        num1, num2 = num2, a * num2 + num1
        den1, den2 = den2, a * den2 + den1


def parse_b_file(path: Path):
    terms = []
    comments = []
    for line in path.read_text().splitlines():
        s = line.strip()
        if not s:
            continue
        if s.startswith("#"):
            comments.append(s)
            continue
        parts = s.split()
        if len(parts) >= 2 and parts[0].isdigit():
            terms.append((int(parts[0]), int(parts[1])))
    return terms, comments


def cert_check(n: int, a: int, b: int, c: int, d: int) -> bool:
    return (
        a > 0 and b > 0 and c > 0 and d > 0 and
        n == a * a * b * b * b and
        n + 1 == c * c * d * d * d and
        is_squarefree_small(b) and is_squarefree_small(d)
    )


def make_row(family_b: int, family_d: int, generator: str, step: int,
             n: int, a: int, b: int, c: int, d: int,
             thresholds: dict[str, int], set355: set[int], set859: set[int],
             known_pp: set[int], a175155: set[int]) -> dict:
    assert cert_check(n, a, b, c, d), (n, a, b, c, d)
    assert b == family_b and d == family_d, "family mismatch"
    left = math.isqrt(n) ** 2 == n
    right = math.isqrt(n + 1) ** 2 == n + 1
    tags = []
    if n > thresholds["N355"]:
        tags.append("gt_A060355_last")
    if n > thresholds["N859"]:
        tags.append("gt_A060859_last")
    if n > thresholds["Pmax"]:
        tags.append("gt_primepuzzles_max")
    return {
        "family_b": family_b,
        "family_d": family_d,
        "generator": generator,
        "step": step,
        "n_digits": len(str(n)),
        "n": n,
        "a": a,
        "b": b,
        "c": c,
        "d": d,
        "left_square": left,
        "right_square": right,
        "neither_square": (not left and not right),
        "gt_A060355_last": n > thresholds["N355"],
        "gt_A060859_last": n > thresholds["N859"],
        "gt_primepuzzles_max": n > thresholds["Pmax"],
        "in_A060355_bfile": n in set355,
        "in_A060859_bfile": n in set859,
        "in_checked_primepuzzles": n in known_pp,
        "left_root_in_A175155_bfile": (left and a in a175155),
        "threshold_tags": ";".join(tags),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--b355", default="results/oeis_A060355_b.txt")
    ap.add_argument("--b859", default="results/oeis_A060859_b.txt")
    ap.add_argument("--live-json", default="results/live_sources.json")
    ap.add_argument("--b175", default="results/oeis_A175155_b.txt")
    ap.add_argument("--out-tsv", default="results/new_terms.tsv")
    ap.add_argument("--out-summary", default="results/summary.json")
    ap.add_argument("--out-canon355", default="results/a060355_canonical.tsv")
    ap.add_argument("--out-fam859", default="results/a060859_families.tsv")
    args = ap.parse_args()
    root = Path(args.root)

    b355, _ = parse_b_file(root / args.b355)
    b859, _ = parse_b_file(root / args.b859)
    b175, _ = parse_b_file(root / args.b175)
    assert len(b355) == 39 and b355[0][1] == 8 and b355[-1][0] == 39
    assert len(b859) == 55 and b859[0][1] == 8 and b859[-1][0] == 55
    N355 = b355[-1][1]
    N859 = b859[-1][1]
    set355 = {v for _, v in b355}
    set859 = {v for _, v in b859}
    set175 = {v for _, v in b175}

    live = json.loads((root / args.live_json).read_text())
    pp = live["prime_puzzles"]
    Pmax = int(pp["max_explicit_n_found"])
    known_pp = {int(x) for x in pp["known_explicit_n_values"]}
    assert Pmax == max(known_pp)
    thresholds = {"N355": N355, "N859": N859, "Pmax": Pmax}

    # ---------- canonicalize the published A060355 terms ----------
    canon355 = []
    fam_seed: dict[tuple[int, int], tuple[int, int, int]] = {}
    for idx, n in b355:
        a, b = canonical(n)
        c, d = canonical(n + 1)
        assert n == a * a * b * b * b and n + 1 == c * c * d * d * d
        assert is_squarefree_small(b) and is_squarefree_small(d)
        left = math.isqrt(n) ** 2 == n
        right = math.isqrt(n + 1) ** 2 == n + 1
        assert left == (b == 1) and right == (d == 1)
        row = {
            "index": idx, "n": n, "a": a, "b": b, "c": c, "d": d,
            "left_square": left, "right_square": right,
            "neither_square": (not left and not right),
        }
        canon355.append(row)
        if d > 1:
            key = (b, d)
            # keep earliest (smallest-index) seed for each family
            if key not in fam_seed:
                fam_seed[key] = (idx, c * d, a * b, n)

    with (root / args.out_canon355).open("w") as f:
        f.write("index\tn\ta\tb\tc\td\tleft_square\tright_square\tneither_square\n")
        for r in canon355:
            f.write(f"{r['index']}\t{r['n']}\t{r['a']}\t{r['b']}\t{r['c']}\t{r['d']}\t"
                    f"{int(r['left_square'])}\t{int(r['right_square'])}\t{int(r['neither_square'])}\n")

    # ---------- canonicalize the published A060859 terms (d=1) ----------
    fam859: dict[int, list[tuple[int, int, int, int]]] = OrderedDict()
    with (root / args.out_fam859).open("w") as f:
        f.write("index\tn\tk_square_root_nplus1\ta\tb\n")
        for idx, n in b859:
            k = math.isqrt(n + 1)
            assert k * k == n + 1
            a, b = canonical(n)
            assert n == a * a * b * b * b and is_squarefree_small(b)
            assert b % 1 == 0
            fam859.setdefault(b, []).append((idx, n, k, a))
            f.write(f"{idx}\t{n}\t{k}\t{a}\t{b}\n")

    # ---------- generate new terms per family ----------
    rows: list[dict] = []

    # Non-d=1 families from A060355
    orbit_cache = {}
    for (b, d), (seed_idx, X0, Y0, seed_n) in sorted(fam_seed.items()):
        m = b * d
        A0, B0 = pell_fundamental(m)
        assert A0 * A0 - m * B0 * B0 == 1
        pending = ["N355", "N859", "Pmax"]
        recorded_steps: dict[int, list[str]] = {}
        X, Y = X0, Y0
        hit_cap = False
        for step in range(0, 5000):
            if d > 1 and X % d == 0 and Y % b == 0:
                n = b * Y * Y
                if cert_check(n, Y // b, b, X // d, d):
                    for tag in list(pending):
                        if n > thresholds[tag]:
                            recorded_steps.setdefault(step, []).append(tag)
                            pending.remove(tag)
                if not pending:
                    break
            if step > 400 or len(str(b * Y * Y)) > 400:
                hit_cap = True
                break
            X, Y = A0 * X + B0 * b * Y, B0 * d * X + A0 * Y
        if hit_cap:
            raise RuntimeError(f"cap reached for family {(b,d)} pending={pending}")
        if (b, d) == (3, 7):
            # also reproduce the published Wroblewski/Prime-Puzzles terms
            ws = []
            X, Y = X0, Y0
            for step in range(0, 29):
                if step in (7, 14, 21, 28):
                    while X % d or Y % b:
                        X, Y = A0 * X + B0 * b * Y, B0 * d * X + A0 * Y
                        step_eff = step
                    ws.append(b * Y * Y)
                X, Y = A0 * X + B0 * b * Y, B0 * d * X + A0 * Y
            orbit_cache["wroblewski_steps_7_14_21_28"] = [str(v) for v in ws]
        for step, tags in sorted(recorded_steps.items()):
            # recover X,Y at this step deterministically
            Xs, Ys = X0, Y0
            for _ in range(step):
                Xs, Ys = A0 * Xs + B0 * b * Ys, B0 * d * Xs + A0 * Ys
            assert Xs % d == 0 and Ys % b == 0
            a, c = Ys // b, Xs // d
            n = a * a * b ** 3
            rows.append(make_row(b, d, "orbit_step", step, n, a, b, c, d,
                                 thresholds, set355, set859, known_pp, set175))
            assert rows[-1]["threshold_tags"]

    # d=1 families (right-square pairs) from A060859
    for b, items in sorted(fam859.items()):
        A, B = pell_fundamental(b)
        assert A * A - b * B * B == 1
        pending = ["N859", "Pmax"]
        recorded_steps = {}
        X, Y = A, B
        hit_cap = False
        for k in range(1, 20000):
            if X * X - b * Y * Y != 1:
                raise RuntimeError("Pell invariant failed")
            if Y % b == 0:
                n = b * Y * Y
                a = Y // b
                if cert_check(n, a, b, X, 1):
                    for tag in list(pending):
                        if n > thresholds[tag]:
                            recorded_steps.setdefault(k, []).append(tag)
                            pending.remove(tag)
                if not pending:
                    break
            if k > 5000 or len(str(b * Y * Y)) > 400:
                hit_cap = True
                break
            X, Y = A * X + b * B * Y, B * X + A * Y
        if hit_cap:
            raise RuntimeError(f"cap reached for d=1 family b={b} pending={pending}")
        for kstep, tags in sorted(recorded_steps.items()):
            Xs, Ys = A, B
            for _ in range(kstep - 1):
                Xs, Ys = A * Xs + b * B * Ys, B * Xs + A * Ys
            assert Xs * Xs - b * Ys * Ys == 1 and Ys % b == 0
            a, c = Ys // b, Xs
            n = a * a * b ** 3
            rows.append(make_row(b, 1, "d1_power", kstep, n, a, b, c, 1,
                                 thresholds, set355, set859, known_pp, set175))
            assert rows[-1]["threshold_tags"]

    # dedupe by n
    dedup = OrderedDict()
    for r in rows:
        if r["n"] in dedup:
            # merge tags if the same term comes from two thresholds (never expected)
            prev = dedup[r["n"]]
            for key in ("gt_A060355_last", "gt_A060859_last", "gt_primepuzzles_max"):
                prev[key] = prev[key] or r[key]
            tset = set(prev["threshold_tags"].split(";")) | set(r["threshold_tags"].split(";"))
            prev["threshold_tags"] = ";".join(t for t in
                ["gt_A060355_last", "gt_A060859_last", "gt_primepuzzles_max"] if t in tset)
        else:
            dedup[r["n"]] = r
    rows = sorted(dedup.values(), key=lambda r: (r["n"], r["family_b"], r["family_d"]))

    columns = ["family_b", "family_d", "generator", "step", "n_digits", "n", "a", "b", "c", "d",
               "left_square", "right_square", "neither_square",
               "gt_A060355_last", "gt_A060859_last", "gt_primepuzzles_max",
               "in_A060355_bfile", "in_A060859_bfile", "in_checked_primepuzzles",
               "left_root_in_A175155_bfile", "threshold_tags"]
    with (root / args.out_tsv).open("w") as f:
        f.write("\t".join(columns) + "\n")
        for r in rows:
            vals = []
            for c in columns:
                v = r[c]
                if isinstance(v, bool):
                    v = int(v)
                vals.append(str(v))
            f.write("\t".join(vals) + "\n")

    # summary
    non_square_new = [r for r in rows if r["neither_square"] and r["gt_A060355_last"] and not r["in_A060859_bfile"]]
    right_new = [r for r in rows if r["right_square"] and r["gt_A060859_last"]]
    left_new = [r for r in rows if r["left_square"] and r["gt_A060355_last"]]
    beyond_pp_new = [r for r in rows if r["gt_primepuzzles_max"] and not r["in_checked_primepuzzles"]]
    def slim(r):
        return {
            "family_b": r["family_b"], "family_d": r["family_d"],
            "generator": r["generator"], "step": r["step"],
            "n_digits": r["n_digits"], "n": str(r["n"]),
            "a": str(r["a"]), "b": r["b"], "c": str(r["c"]), "d": r["d"],
            "neither_square": r["neither_square"],
            "right_square": r["right_square"],
            "threshold_tags": r["threshold_tags"],
            "in_checked_primepuzzles": r["in_checked_primepuzzles"],
            "left_root_in_A175155_bfile": r["left_root_in_A175155_bfile"],
        }
    summary = {
        "frontier": {
            "A060355_b_file_terms": len(b355),
            "A060355_last_n": str(N355),
            "A060355_last_digits": len(str(N355)),
            "A060859_b_file_terms": len(b859),
            "A060859_last_n": str(N859),
            "A060859_last_digits": len(str(N859)),
            "primepuzzles_max_explicit_n": str(Pmax),
            "primepuzzles_max_explicit_digits": len(str(Pmax)),
        },
        "families": {
            "non_d1_families_from_A060355": sorted([list(k) for k in fam_seed.keys()]),
            "d1_families_from_A060859": sorted(fam859.keys()),
            "orbit_cache": orbit_cache,
        },
        "new_terms_total": len(rows),
        "new_terms_not_in_A060355_or_A060859_b_files": sum(1 for r in rows
            if not r["in_A060355_bfile"] and not r["in_A060859_bfile"]),
        "left_square_rows_implicit_in_A175155": sum(1 for r in rows if r["left_root_in_A175155_bfile"]),
        "smallest_neither_square_beyond_A060355": slim(non_square_new[0]) if non_square_new else None,
        "smallest_right_square_beyond_A060859": slim(right_new[0]) if right_new else None,
        "smallest_left_square_beyond_A060355": slim(left_new[0]) if left_new else None,
        "smallest_term_beyond_primepuzzles_max": slim(beyond_pp_new[0]) if beyond_pp_new else None,
        "wroblewski_primepuzzles_reproduced": (
            orbit_cache.get("wroblewski_steps_7_14_21_28", []) and
            set(orbit_cache["wroblewski_steps_7_14_21_28"]).issubset(
                {str(v) for v in pp["known_explicit_n_values"]})
        ),
    }
    (root / args.out_summary).write_text(json.dumps(summary, indent=2) + "\n")

    print(f"published A060355 terms canonicalized: {len(canon355)}")
    print(f"non-d=1 families: {sorted(fam_seed.keys())}")
    print(f"d=1 families: {sorted(fam859.keys())}")
    print(f"new certificate rows: {len(rows)}")
    for r in rows:
        print(f"  family=({r['family_b']},{r['family_d']}) gen={r['generator']} step={r['step']} "
              f"digits={r['n_digits']} tags={r['threshold_tags']} "
              f"knownPP={int(r['in_checked_primepuzzles'])} square=({int(r['left_square'])},{int(r['right_square'])})")
    print(f"wrote {args.out_tsv}")
    print(f"wrote {args.out_summary}")
    print(f"wrote {args.out_canon355}")
    print(f"wrote {args.out_fam859}")
    print("status=OK")


if __name__ == "__main__":
    main()
