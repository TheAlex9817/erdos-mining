#!/usr/bin/env python3
"""Independent verification for the Erdos #365 Pell-family package.

Does not import the main generator.  It re-checks every certificate directly
from the definition, using only exact integer arithmetic, trial division for
the small squarefree kernels, and the saved b-files/live-source summary.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_b(path: Path):
    terms = []
    for line in path.read_text().splitlines():
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        parts = s.split()
        if len(parts) >= 2 and parts[0].isdigit():
            terms.append((int(parts[0]), int(parts[1])))
    return terms


def squarefree_trial(n: int) -> bool:
    if n < 1:
        return False
    p = 2
    while p * p <= n:
        if n % (p * p) == 0:
            return False
        p += 1
    return True


def read_tsv(path: Path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def main():
    checks = 0
    errors = []

    def req(cond, msg):
        nonlocal checks
        checks += 1
        if not cond:
            errors.append(msg)

    live = json.loads((ROOT / "results/live_sources.json").read_text())
    summary = json.loads((ROOT / "results/summary.json").read_text())

    b355 = parse_b(ROOT / "results/oeis_A060355_b.txt")
    b859 = parse_b(ROOT / "results/oeis_A060859_b.txt")
    b175 = parse_b(ROOT / "results/oeis_A175155_b.txt")
    req(len(b355) == 39 and b355[0][1] == 8, "A060355 b-file length/first")
    req(len(b859) == 55 and b859[0][1] == 8, "A060859 b-file length/first")
    req(len(b175) == 292, "A175155 b-file length")
    N355 = b355[-1][1]
    N859 = b859[-1][1]
    set355 = {v for _, v in b355}
    set859 = {v for _, v in b859}
    set175 = {v for _, v in b175}
    Pmax = int(live["prime_puzzles"]["max_explicit_n_found"])
    known_pp = {int(x) for x in live["prime_puzzles"]["known_explicit_n_values"]}
    req(Pmax == max(known_pp), "Pmax equals max checked PrimePuzzles known")

    # 1. independent check of the published canonical tables ---------------
    c355 = read_tsv(ROOT / "results/a060355_canonical.tsv")
    req(len(c355) == 39, "canonical A060355 row count")
    for row, (idx, n0) in zip(c355, b355):
        n = int(row["n"]); a = int(row["a"]); b = int(row["b"])
        c = int(row["c"]); d = int(row["d"])
        req(int(row["index"]) == idx and n == n0, f"A060355 idx/n mismatch {idx}")
        req(n == a * a * b ** 3, f"A060355 n=a^2 b^3 failed {idx}")
        req(n + 1 == c * c * d ** 3, f"A060355 n+1=c^2 d^3 failed {idx}")
        req(squarefree_trial(b) and squarefree_trial(d), f"A060355 b/d not squarefree {idx}")
        req(math.gcd(b, d) == 1, f"A060355 gcd(b,d)!=1 {idx}")
        left = math.isqrt(n) ** 2 == n
        right = math.isqrt(n + 1) ** 2 == n + 1
        req(bool(int(row["left_square"])) == left, f"A060355 left flag {idx}")
        req(bool(int(row["right_square"])) == right, f"A060355 right flag {idx}")

    f859 = read_tsv(ROOT / "results/a060859_families.tsv")
    req(len(f859) == 55, "A060859 family row count")
    for row, (idx, n0) in zip(f859, b859):
        n = int(row["n"]); a = int(row["a"]); b = int(row["b"]); k = int(row["k_square_root_nplus1"])
        req(int(row["index"]) == idx and n == n0, f"A060859 idx/n mismatch {idx}")
        req(k * k == n + 1, f"A060859 k^2=n+1 failed {idx}")
        req(n == a * a * b ** 3, f"A060859 n=a^2 b^3 failed {idx}")
        req(squarefree_trial(b), f"A060859 b not squarefree {idx}")

    # 2. independent check of every new certificate -------------------------
    rows = read_tsv(ROOT / "results/new_terms.tsv")
    req(len(rows) == summary["new_terms_total"], "new_terms row count matches summary")
    seen_n = set()
    for i, row in enumerate(rows):
        n = int(row["n"]); a = int(row["a"]); b = int(row["b"])
        c = int(row["c"]); d = int(row["d"])
        tag = f"row {i} family=({row['family_b']},{row['family_d']}) step={row['step']}"
        req(str(n) not in seen_n, f"duplicate n in {tag}")
        seen_n.add(str(n))
        req(int(row["n_digits"]) == len(str(n)), f"digits mismatch {tag}")
        req(b == int(row["family_b"]) and d == int(row["family_d"]), f"family mismatch {tag}")
        req(a > 0 and c > 0 and b > 0 and d > 0, f"nonpositive param {tag}")
        req(n == a * a * b ** 3, f"n=a^2 b^3 failed {tag}")
        req(n + 1 == c * c * d ** 3, f"n+1=c^2 d^3 failed {tag}")
        req(squarefree_trial(b), f"b not squarefree {tag}")
        req(squarefree_trial(d), f"d not squarefree {tag}")
        req(math.gcd(b, d) == 1, f"gcd(b,d)!=1 {tag}")
        # generalized Pell identity with X=cd, Y=ab
        X = c * d
        Y = a * b
        req(d * X * X - b * Y * Y == 1, f"Pell identity failed {tag}")
        left = math.isqrt(n) ** 2 == n
        right = math.isqrt(n + 1) ** 2 == n + 1
        req(bool(int(row["left_square"])) == left, f"left flag {tag}")
        req(bool(int(row["right_square"])) == right, f"right flag {tag}")
        req(bool(int(row["neither_square"])) == (not left and not right), f"neither flag {tag}")
        req(bool(int(row["gt_A060355_last"])) == (n > N355), f"gt355 flag {tag}")
        req(bool(int(row["gt_A060859_last"])) == (n > N859), f"gt859 flag {tag}")
        req(bool(int(row["gt_primepuzzles_max"])) == (n > Pmax), f"gtP flag {tag}")
        req(bool(int(row["in_A060355_bfile"])) == (n in set355), f"in355 flag {tag}")
        req(bool(int(row["in_A060859_bfile"])) == (n in set859), f"in859 flag {tag}")
        req(bool(int(row["in_checked_primepuzzles"])) == (n in known_pp), f"knownPP flag {tag}")
        req(bool(int(row["left_root_in_A175155_bfile"])) == (left and a in set175),
            f"A175155 root flag {tag}")
        req(n not in set355 and n not in set859, f"new term appears in b-file {tag}")
        req(n > N355, f"new term not beyond A060355 last {tag}")

    # 3. summary consistency ------------------------------------------------
    req(summary["frontier"]["A060355_last_n"] == str(N355), "summary N355")
    req(summary["frontier"]["A060859_last_n"] == str(N859), "summary N859")
    req(summary["frontier"]["primepuzzles_max_explicit_n"] == str(Pmax), "summary Pmax")
    req(summary["new_terms_total"] == len(rows), "summary total")
    req(summary["smallest_neither_square_beyond_A060355"]["n"] == next(
        r["n"] for r in rows if int(r["neither_square"]) == 1 and int(r["gt_A060355_last"]) == 1
    ), "summary smallest neither-square")
    req(summary["smallest_right_square_beyond_A060859"]["n"] == next(
        r["n"] for r in rows if int(r["right_square"]) == 1 and int(r["gt_A060859_last"]) == 1
    ), "summary smallest right-square")
    req(summary["smallest_term_beyond_primepuzzles_max"]["n"] == next(
        r["n"] for r in rows if int(r["gt_primepuzzles_max"]) == 1 and int(r["in_checked_primepuzzles"]) == 0
    ), "summary smallest beyond Pmax")

    # 4. live-source assertions independent of the main parser --------------
    mm = live["mathmining"]
    req(mm["raw_row_count"] == 1712 and mm["noorig_key_count"] == 160, "mathmining counts")
    req(len(mm["rows_for_365"]) == 1, "mathmining 365 row count")
    req(mm["rows_for_365"][0]["slug"] == "2hw4be", "mathmining 365 slug")
    req(mm["rows_for_365"][0]["in_noorig"] is False, "365 row not NOORIG")
    req(mm["problem_365_in_noorig"] is False, "365 not in NOORIG")
    req(mm["has_thealex9817_ruby_for_365"] is False, "no our ruby for 365")
    req(live["erdosproblems"]["oeis_links"] == ["A060355", "A060859", "A175155"], "OEIS links")
    req(live["erdosproblems"]["last_edited"] == "20 December 2026", "erdosproblems edit date")
    req(live["epday"]["status_open"] is True, "epday open")
    req(live["oeis"]["A060355"]["last_term"] == str(N355), "live A060355 endpoint")
    req(live["oeis"]["A060859"]["last_term"] == str(N859), "live A060859 endpoint")
    # copied b-files match live hashes
    for live_name, copy_name in [
        ("A060355_b.txt", "results/oeis_A060355_b.txt"),
        ("A060859_b.txt", "results/oeis_A060859_b.txt"),
        ("A175155_b.txt", "results/oeis_A175155_b.txt"),
    ]:
        req(live["source_files"][live_name]["sha256"] == sha256_file(ROOT / copy_name),
            f"hash copy match {copy_name}")

    # 5. PrimePuzzles explicit pairs and Wroblewski reproduction -----------
    pp = live["prime_puzzles"]
    req(pp["max_explicit_digits"] == 129, "Pmax digits")
    req(pp["vantieghem_pair"]["digits"] == 95, "Vantieghem digits")
    req(pp["vantieghem_pair"]["x_factorization_checks"], "Vantieghem x factorization")
    req(pp["vantieghem_pair"]["x_plus_1_factorization_checks"], "Vantieghem x+1 factorization")
    req(summary["wroblewski_primepuzzles_reproduced"] is True,
        "Wroblewski reproduction flag")
    wvals = set(summary["families"]["orbit_cache"]["wroblewski_steps_7_14_21_28"])
    req(len(wvals) == 4 and wvals.issubset({str(v) for v in known_pp}),
        "Wroblewski orbit values equal PrimePuzzles terms")

    # 6. resource/file size checks -----------------------------------------
    files = [p for p in ROOT.rglob("*") if p.is_file() and p.name != "manifest.sha256"]
    max_sz = max(p.stat().st_size for p in files)
    req(max_sz < 100 * 1024 * 1024, "no package file exceeds 100 MB")
    result_files = [p for p in (ROOT / "results").rglob("*") if p.is_file()]
    req(max(p.stat().st_size for p in result_files) < 100 * 1024 * 1024,
        "no result file exceeds 100 MB")

    if errors:
        for e in errors[:20]:
            print("FAIL:", e)
        print(f"checks={checks} failures={len(errors)}")
        print("status=PASS" if not errors else "status=FAIL")
        raise SystemExit(1)
    print(f"checks={checks} failures=0")
    print(f"new certificate rows verified: {len(rows)}")
    print(f"published A060355 canonical rows verified: {len(c355)}")
    print(f"published A060859 family rows verified: {len(f859)}")
    print(f"largest file in package: {max_sz} bytes")
    print("status=PASS")


if __name__ == "__main__":
    main()
