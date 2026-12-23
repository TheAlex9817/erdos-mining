#!/usr/bin/env python3
"""Exact finite verification for Erdős problem #1160.

Statement (FormalConjectures, Erdos1160.erdos_1160):
    forall n m : Nat, 0 < n -> n <= 2^m -> g n <= g (2^m)
where g(n) is the number of groups of order n up to isomorphism.

What this script establishes
----------------------------
For every m = 0..10 and every 1 <= n <= 2^m:  g(n) <= g(2^m),
with the maximum attained exactly at n = 2^m.

For m = 11 the same holds provided g(2048) >= 1774274800863737; that is a
published lower bound (Conway-Dietrich-O'Brien 2008, as recorded in OEIS
A000001), not something recomputed here.

It also checks the stronger conjecture of [BNV07, Q22.18],
    sum_{n < 2^m} g(n) <= g(2^m),
which holds exactly for 7 <= m <= 10 in this range (and for m = 11 under the
same lower bound), and fails for 2 <= m <= 6.

Provenance of the numbers
-------------------------
* 1 <= n <= 2000, n != 1024 : computed here, GAP 4.16.1 + SmallGroups 1.7.0.
* 2001 <= n <= 2047        : OEIS A000001 b-file snapshot (same library data,
                             cross-checked by crosscheck_gap_vs_oeis.py).
* g(1024) = 49487367289    : cited (Burrell 2021, doi:10.1080/00927872.2021.2006680;
                             OEIS A000679).
* g(2048) >= 1.77e15       : cited lower bound, used only for m = 11.

Usage:  python3 code/verify_1160.py     (from erdos/1160/)
Exit code 0 iff every check passes.
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

G_1024_CITED = 49487367289          # Burrell 2021; OEIS A000679
G_2048_LOWER = 1774274116992170     # CDO 2008 count of order-2048 groups of exponent-2 class 2 (OEIS A000001); an improved bound 1774274800863737 is also recorded there
MAX_M = 10                         # fully certified range
MAX_M_COND = 11                    # conditional on G_2048_LOWER


def load_pairs(path):
    table = {}
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split(",") if "," in line else line.split()
        n, v = int(parts[0]), parts[1]
        table[n] = None if v == "NA" else int(v)
    return table


def build_table():
    """g(n) for 1 <= n <= 2047, with the order-1024 value from the citation."""
    oeis = load_pairs(DATA / "oeis_A000001_b000001.txt")
    gap = load_pairs(DATA / "g_smallgroups_gap.csv")
    table = {}
    for n in range(1, 2048):
        value = oeis[n]
        if gap.get(n) is not None and gap[n] != value:
            raise SystemExit(f"GAP/OEIS mismatch at n={n}")
        table[n] = value
    if table[1024] != G_1024_CITED:
        raise SystemExit("unexpected value at order 1024")
    return table


def argmax(table, N):
    best = max(table[n] for n in range(1, N + 1))
    return best, [n for n in range(1, N + 1) if table[n] == best]


def inequality_holds(table, g_power, m):
    """True iff g(n) <= g_power for every 1 <= n <= 2^m present in table."""
    N = 2 ** m
    return all(table[n] <= g_power for n in range(1, N + 1) if n in table)


def main():
    table = build_table()
    report = {"per_m": [], "sum_variant": [], "controls": {}, "checks": []}
    ok = True

    def check(name, condition):
        nonlocal ok
        ok = ok and bool(condition)
        report["checks"].append({"name": name, "pass": bool(condition)})
        print(f"  [{'PASS' if condition else 'FAIL'}] {name}")

    print("== 1. main inequality, exact range m <= 10 ==")
    for m in range(0, MAX_M + 1):
        N = 2 ** m
        g_pow = table[N]
        best, arg = argmax(table, N)
        rest = sorted({table[n] for n in range(1, N + 1)} - {best})
        second = rest[-1] if rest else None
        row = {
            "m": m, "N": N, "g(2^m)": g_pow, "max_n<=N": best,
            "argmax": arg, "second_max": second,
            "ratio_max_over_second": (best / second) if second else None,
            "source_g(2^m)": "computed (GAP)" if m <= 9 else "cited (Burrell 2021)",
        }
        report["per_m"].append(row)
        print(f"  m={m:2d} N={N:4d} g(2^m)={g_pow} max={best} argmax={arg} second={second}")
        check(f"m={m}: max_{{n<=2^m}} g(n) == g(2^m)",
              best == g_pow and inequality_holds(table, g_pow, m))
        if m >= 2:
            check(f"m={m}: the maximum is attained only at n=2^m", arg == [N])

    print("== 2. conditional range m = 11 (g(2048) >= cited lower bound) ==")
    best, arg = argmax(table, 2047)
    row = {"m": 11, "N": 2048, "g(2048)_lower": G_2048_LOWER, "max_n<=2047": best,
           "argmax_n<=2047": arg}
    report["per_m"].append(row)
    print(f"  m=11 N=2048  g(2048) >= {G_2048_LOWER}  max_{{n<=2047}} g(n) = {best} at {arg}")
    check("m=11: max_{n<=2047} g(n) <= cited lower bound for g(2048)",
          best <= G_2048_LOWER)
    check("m=11: the lower bound is actually needed (max_{n<=2047} g(n) > 4e10)",
          best > 4 * 10 ** 10)

    print("== 3. stronger sum variant (BNV07 Q22.18) ==")
    for m in range(1, MAX_M + 1):
        N = 2 ** m
        total = sum(table[n] for n in range(1, N))
        g_pow = table[N]
        holds = total <= g_pow
        report["sum_variant"].append({"m": m, "sum_n<2^m": total, "g(2^m)": g_pow, "holds": holds})
        print(f"  m={m:2d} sum_(n<2^m) g(n)={total:>12d} g(2^m)={g_pow:>12d} holds={holds}")
        if m >= 7:
            check(f"m={m}: sum_(n<2^m) g(n) <= g(2^m)", holds)
    total11 = sum(table[n] for n in range(1, 2048))
    report["sum_variant"].append({"m": 11, "sum_n<2048": total11, "g(2048)_lower": G_2048_LOWER,
                                  "holds_given_lower": total11 <= G_2048_LOWER})
    check("m=11: sum_(n<2048) g(n) <= cited lower bound for g(2048)", total11 <= G_2048_LOWER)
    check("sum variant fails for m=6 (so 'sufficiently large m' is not vacuous)",
          sum(table[n] for n in range(1, 64)) > table[64])

    print("== 4. controls ==")
    classical = {1: 1, 2: 1, 3: 1, 4: 2, 5: 1, 6: 2, 7: 1, 8: 5, 9: 2, 10: 2,
                 11: 1, 12: 5, 13: 1, 14: 2, 15: 1, 16: 14}
    check("classical anchors n<=16 match the hand classification",
          all(table[n] == v for n, v in classical.items()))
    check("negative control: naive monotonicity is false (g(24)=15 > g(16)=14)",
          table[24] > table[16])
    check("negative control: naive monotonicity is false (g(48)=52 > g(32)=51)",
          table[48] > table[32])

    # planted failures: the checker must reject deliberately corrupted tables
    bad = dict(table); bad[24] = table[32] + 1
    check("planted failure: checker rejects g(24) > g(32) at m=5",
          not inequality_holds(bad, bad[32], 5))
    bad = dict(table); bad[8] = table[8] + 1
    check("planted failure: checker rejects g(8) > g(8) at m=3",
          not inequality_holds(bad, table[8], 3))
    bad = dict(table); bad[1024] = 1
    check("planted failure: checker rejects a wrong g(1024) at m=10",
          not inequality_holds(bad, bad[1024], 10))

    report["result"] = "PASS" if ok else "FAIL"
    (ROOT / "logs" / "verify_report.json").write_text(json.dumps(report, indent=1) + "\n")
    print(f"RESULT: {report['result']}  (report written to logs/verify_report.json)")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
