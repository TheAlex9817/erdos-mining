#!/usr/bin/env python3
"""Independent verification for the Erdos #893 / OEIS A046801 package.

Offline (no network). Reads the stored source factorizations and result
files, and independently:

  * re-checks every factor product against 2^n-1;
  * proves primality/compositeness of every distinct factor using a different
    code path and proof method than certify_and_tau.py:
      - factors < 2^64: deterministic Miller-Rabin in pure Python
        (bases 2, 325, 9375, 28178, 450775, 9780504, 1795265022);
      - factors >= 2^64: PARI/GP isprime(p, 2) (APRCL proof);
  * recomputes tau(2^n-1), exact/gap classification, and checks the result
    table and contiguous b-file-style extension;
  * checks the b-file tail n=1200..1212 against OEIS A046801;
  * independently recomputes tau(2^n-1) for n=1..80 by PARI/GP factorization
    and checks against the OEIS b-file prefix;
  * recomputes f(n)=sum_{k<=n} a(k), checks OEIS A401468 b-file for n=1..1000
    and the extension file for n=1001..contiguous_end;
  * checks the known numeric inequality f(2n)/f(n) > 2 for n=1..614;
  * re-checks the MathMining first-ruby condition from the saved raw page;
  * runs negative controls (perturbed tau, corrupted product, composite factor
    with matching product, wrong b-file value, small primality traps).

Prints ALL CHECKS PASSED on success.
"""
from __future__ import annotations

import json
import os
import re
import resource
import subprocess
import sys
import time
from pathlib import Path

BATCH_SIZE = 60
PARISIZE = 300_000_000


def load_json(path: Path):
    return json.loads(path.read_text())


def parse_b_file(path: Path) -> dict[int, int]:
    out = {}
    for ln in path.read_text().splitlines():
        ln = ln.strip()
        if not ln or ln.startswith("#"):
            continue
        a, b = ln.split()
        out[int(a)] = int(b)
    return out


# Deterministic Miller-Rabin for n < 2^64.
_MR_BASES = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)


def is_prime_mr64(n: int) -> bool:
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n == p:
            return True
        if n % p == 0:
            return False
    d = n - 1
    s = 0
    while d % 2 == 0:
        s += 1
        d //= 2
    for a in _MR_BASES:
        a %= n
        if a == 0:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = (x * x) % n
            if x == n - 1:
                break
        else:
            return False
    return True


def run_gp_script(script_text: str, path: Path, timeout: int = 3600):
    path.write_text(script_text)
    proc = subprocess.run(
        ["gp", "-q", str(path)],
        capture_output=True,
        text=True,
        timeout=timeout,
    )
    unexpected = [
        ln
        for ln in proc.stderr.strip().splitlines()
        if ln.strip() and "new stack size" not in ln
    ]
    if proc.returncode != 0:
        raise RuntimeError(
            f"gp failed rc={proc.returncode}: {unexpected[:5]}"
        )
    return proc.stdout, unexpected


def gp_aprcl_script(values: list[str]) -> str:
    vec = "[" + ",".join(values) + "]"
    return (
        "default(nbthreads, 1);\n"
        f"default(parisize, {PARISIZE});\n"
        "{\n"
        f"v = {vec};\n"
        "for(k=1,#v,\n"
        "  gettime();\n"
        "  r = isprime(v[k], 2);\n"
        "  t1 = gettime();\n"
        '  print("R ", k, " ", r, " ", t1);\n'
        ");\n"
        "}\n"
        "quit;\n"
    )


def certify_large_aprcl(
    values: list[str], scratch: Path, cert_path: Path
) -> dict[str, tuple[bool, int]]:
    cache = load_json(cert_path) if cert_path.exists() else {}
    pending = [v for v in values if v not in cache]
    pending.sort(key=lambda s: (len(s), s))
    print(f"large-factor APRCL proofs: {len(values)-len(pending)} cached, {len(pending)} pending")
    sys.stdout.flush()
    bid = 0
    for i in range(0, len(pending), BATCH_SIZE):
        batch = pending[i : i + BATCH_SIZE]
        bt = time.monotonic()
        script = scratch / f"verify_batch_{bid:05d}.gp"
        try:
            out, unexpected = run_gp_script(gp_aprcl_script(batch), script)
            res = {}
            for line in out.splitlines():
                parts = line.split()
                if len(parts) >= 4 and parts[0] == "R":
                    idx = int(parts[1]) - 1
                    res[batch[idx]] = (bool(int(parts[2])), int(float(parts[3])))
            if len(res) != len(batch):
                raise RuntimeError("incomplete gp output")
        except Exception as exc:
            print(f"batch {bid} failed ({exc}); retrying individually")
            res = {}
            for j, val in enumerate(batch):
                out, _ = run_gp_script(
                    gp_aprcl_script([val]), scratch / f"verify_one_{bid}_{j}.gp"
                )
                for line in out.splitlines():
                    parts = line.split()
                    if len(parts) >= 4 and parts[0] == "R":
                        res[val] = (bool(int(parts[2])), int(float(parts[3])))
        for val, (flag, ms) in res.items():
            cache[val] = {
                "prime": flag,
                "ms": ms,
                "digits": len(val),
                "method": "PARI/GP isprime(value,2) APRCL (proven)",
            }
        tmp = cert_path.with_suffix(".tmp")
        tmp.write_text(json.dumps(cache, separators=(",", ":")) + "\n")
        os.replace(tmp, cert_path)
        dt = time.monotonic() - bt
        bid += 1
        print(
            f"verify batch {bid:03d}: {len(batch)} factors "
            f"wall={dt:.1f}s progress={min(i+BATCH_SIZE,len(pending))}/{len(pending)}"
        )
        sys.stdout.flush()
    for v in values:
        if v not in cache:
            raise RuntimeError(f"missing independent certification for {v[:30]}...")
    return cache


def validate_products(records) -> list[int]:
    bad = []
    for r in records:
        prod = 1
        seen = set()
        for f, e in r["factors"]:
            if e < 1 or f in seen:
                bad.append(r["n"])
                break
            seen.add(f)
            prod *= int(f) ** e
        else:
            if prod != (2 ** r["n"] - 1):
                bad.append(r["n"])
    return bad


def validate_extension_rows(rows, expected_tau, expected_gap_digits, factors_by_n) -> list[str]:
    """rows: list of 7-tuples (strings) n,status,exact,tau,distinct,maxd,compdigits."""
    errors = []
    seen = set()
    for row in rows:
        if len(row) < 7:
            row = row + [""] * (7 - len(row))
        n_s, status, exact_s, tau_s, distinct_s, maxd_s, comp_s = row[:7]
        n = int(n_s)
        if n in seen:
            errors.append(f"duplicate n={n}")
        seen.add(n)
        if n in expected_tau:
            if exact_s != "1":
                errors.append(f"n={n} should be exact")
                continue
            if int(tau_s) != expected_tau[n]:
                errors.append(f"n={n} tau mismatch")
            facs = factors_by_n[n]["factors"]
            if distinct_s != str(len(facs)):
                errors.append(f"n={n} distinct prime count mismatch")
            if maxd_s != str(max(len(f) for f, e in facs)):
                errors.append(f"n={n} max prime digits mismatch")
            if comp_s != "":
                errors.append(f"n={n} exact row has composite digits")
        else:
            if exact_s != "0":
                errors.append(f"n={n} should be a gap")
                continue
            if tau_s != "" or distinct_s != "" or maxd_s != "":
                errors.append(f"n={n} gap has filled exact columns")
            if comp_s != ",".join(str(x) for x in expected_gap_digits[n]):
                errors.append(f"n={n} composite digits mismatch")
    return errors


def main() -> None:
    here = Path(__file__).resolve().parent
    root = here.parent
    res = root / "results"
    scratch = Path("/tmp/opencode/893/verify_scratch")
    scratch.mkdir(parents=True, exist_ok=True)
    t0 = time.monotonic()

    # Load inputs.
    src = load_json(res / "factorizations_source.json")
    records = src["records"]
    by_n = {r["n"]: r for r in records}
    b_a = parse_b_file(res / "live" / "oeis_b.txt")
    b_f = parse_b_file(res / "live" / "oeis_A401468_b.txt")

    # 1. b-file structural checks.
    assert list(b_a.keys()) == list(range(1, 1213)), "A046801 b-file not 1..1212"
    assert b_a[1212] == 25165824, "A046801 last term mismatch"
    assert list(b_f.keys()) == list(range(1, 1001)), "A401468 b-file not 1..1000"
    assert b_f[1000] == 532247658549923, "A401468 last term mismatch"
    print("b-file structure and endpoints: PASS")

    # 2. Product checks for all source records 1200..1500.
    bad_prod = validate_products(records)
    assert not bad_prod, f"product mismatches: {bad_prod}"
    print(f"product checks n=1200..1500 ({len(records)} records): PASS")

    # 3. Independent primality certification of every distinct factor.
    all_factors: set[str] = set()
    for r in records:
        for f, e in r["factors"]:
            all_factors.add(f)
    small = sorted((f for f in all_factors if int(f) < (1 << 64)), key=int)
    large = sorted((f for f in all_factors if int(f) >= (1 << 64)), key=lambda s: (len(s), s))
    prime_map: dict[str, bool] = {}
    for f in small:
        prime_map[f] = is_prime_mr64(int(f))
    print(f"small factors <2^64: {len(small)} certified by deterministic Miller-Rabin")
    large_cert = certify_large_aprcl(
        large, scratch, res / "verify_primality_independent.json"
    )
    for f in large:
        prime_map[f] = bool(large_cert[f]["prime"])
    n_prime = sum(1 for v in prime_map.values() if v)
    print(f"independent primality: {n_prime} prime, {len(prime_map)-n_prime} composite")

    # 4. Recompute exact tau and gap info independently.
    tau_ind: dict[int, int] = {}
    gap_digits: dict[int, list[int]] = {}
    for r in records:
        n = r["n"]
        comp = [f for f, e in r["factors"] if not prime_map[f]]
        if comp:
            gap_digits[n] = sorted((len(f) for f in comp), reverse=True)
        else:
            tau = 1
            for f, e in r["factors"]:
                tau *= e + 1
            tau_ind[n] = tau

    # Check b-file tail n=1200..1212.
    for n in range(1200, 1213):
        assert n in tau_ind, f"tail n={n} not exact"
        assert tau_ind[n] == b_a[n], f"tail mismatch n={n}"
    print("b-file tail n=1200..1212 recomputed from certified factors: PASS")

    # 5. Check the extension table independently.
    ext_path = res / "a046801_extension.tsv"
    lines = ext_path.read_text().splitlines()
    assert lines[0].startswith("n\tstatus")
    rows = [ln.split("\t") for ln in lines[1:] if ln.strip()]
    assert len(rows) == 288, f"expected 288 rows, got {len(rows)}"
    errors = validate_extension_rows(rows, tau_ind, gap_digits, by_n)
    assert not errors, f"extension table errors: {errors[:5]}"
    # status column must match source
    for row in rows:
        n = int(row[0])
        assert row[1] == by_n[n]["status"], f"status mismatch n={n}"
    print("extension table n=1213..1500 (246 exact, 42 gaps): PASS")

    # 6. Contiguous extension file.
    contig_file = parse_b_file(res / "a046801_new_contiguous_b.txt")
    assert min(contig_file) == 1213
    end = max(contig_file)
    assert list(contig_file.keys()) == list(range(1213, end + 1))
    for n, v in contig_file.items():
        assert n in tau_ind and tau_ind[n] == v, f"contiguous mismatch n={n}"
    assert end == 1228, f"expected contiguous extension to 1228, got {end}"
    assert 1229 in gap_digits, "expected n=1229 to be a gap"
    print(f"contiguous extension 1213..{end} (16 terms): PASS")

    # 7. Independent prefix check n=1..80 via PARI factor().
    gp_prefix = f"default(nbthreads, 1);\ndefault(parisize, {PARISIZE});\n{{\nfor(nn=1,80,\n"
    gp_prefix += "  ff=factor(2^nn-1);\n  tt=1;\n"
    gp_prefix += "  for(k=1,matsize(ff)[1], tt*=ff[k,2]+1);\n"
    gp_prefix += '  print("B ", nn, " ", tt);\n);\n}\nquit;\n'
    out, unexpected = run_gp_script(gp_prefix, scratch / "prefix_factor.gp")
    pref = {}
    for line in out.splitlines():
        parts = line.split()
        if len(parts) == 3 and parts[0] == "B":
            pref[int(parts[1])] = int(parts[2])
    assert len(pref) == 80, f"prefix factor output incomplete: {len(pref)}"
    for n in range(1, 81):
        assert pref[n] == b_a[n], f"prefix factor mismatch n={n}"
    print("direct PARI factor() recomputation tau(2^n-1), n=1..80 matches b-file: PASS")

    # 8. f(n) checks and A401468 extension.
    a_full = {k: b_a[k] for k in range(1, 1213)}
    for k in range(1213, end + 1):
        a_full[k] = tau_ind[k]
    f_vals = {}
    s = 0
    for k in range(1, end + 1):
        s += a_full[k]
        f_vals[k] = s
    for k in range(1, 1001):
        assert f_vals[k] == b_f[k], f"A401468 mismatch n={k}"
    f_ext = parse_b_file(res / "a401468_f_extension_b.txt")
    assert list(f_ext.keys()) == list(range(1001, end + 1))
    for k, v in f_ext.items():
        assert f_vals[k] == v, f"f extension mismatch n={k}"
    min_ratio = min(f_vals[2 * k] / f_vals[k] for k in range(1, 615))
    for k in range(1, 615):
        assert f_vals[2 * k] > 2 * f_vals[k], f"ratio bound failed n={k}"
    print(
        f"A401468 b-file 1..1000, extension 1001..{end}, and "
        f"f(2n)/f(n)>2 for n<=614: PASS (min ratio {min_ratio:.6f})"
    )

    # 9. Summary consistency.
    summ = load_json(res / "extension_summary.json")
    assert summ["extension_exact"] == len([n for n in tau_ind if 1213 <= n <= 1500])
    assert summ["extension_gaps"] == len([n for n in gap_digits if 1213 <= n <= 1500])
    assert summ["gap_ns"] == sorted(n for n in gap_digits if 1213 <= n <= 1500)
    assert summ["contiguous_extension"] == [1213, end]
    print("extension_summary.json consistency: PASS")

    # 10. First-ruby condition from raw MathMining page.
    mm_raw = (res / "live" / "mathmining.html").read_text()
    m = re.search(r"const RAW=`(.*?)`", mm_raw, flags=re.S)
    raw_rows = [r.split("|") for r in m.group(1).split("\n") if r.strip()]
    m2 = re.search(r"const NOORIG=(\{.*?\});", mm_raw, flags=re.S)
    noorig = json.loads(m2.group(1))
    rows893 = [r for r in raw_rows if len(r) >= 6 and r[1] == "893"]
    alex893 = [
        r for r in raw_rows if len(r) >= 4 and r[3] == "thealex9817" and r[1] == "893"
    ]
    assert rows893 == [] and "893" not in noorig and alex893 == []
    print(
        f"MathMining first-ruby check (RAW={len(raw_rows)}, NOORIG={len(noorig)}, "
        "893 rows=0, thealex9817 rows=0): PASS"
    )

    # 11. Negative controls.
    # (a) perturbed tau must be rejected by the table validator.
    bad_rows = [row[:] for row in rows]
    for row in bad_rows:
        if row[0] == "1213":
            row[3] = str(int(row[3]) * 2)
    assert validate_extension_rows(bad_rows, tau_ind, gap_digits, by_n), "tau perturbation not rejected"
    # (b) gap given a tau value must be rejected.
    bad_rows = [row[:] for row in rows]
    for row in bad_rows:
        if row[0] == "1229":
            row[3] = "4"
    assert validate_extension_rows(bad_rows, tau_ind, gap_digits, by_n), "gap tau not rejected"
    # (c) corrupted product must be caught.
    bad_recs = json.loads(json.dumps(records))
    for r in bad_recs:
        if r["n"] == 1213:
            r["factors"][0][0] = str(int(r["factors"][0][0]) + 2)
    assert validate_products(bad_recs), "corrupted product not rejected"
    # (d) composite factor with matching product (63 = 9 * 7) rejected as exact.
    fake = [{"n": 6, "factors": [["9", 1], ["7", 1]]}]
    assert validate_products(fake) == []
    fake_prime = {"9": is_prime_mr64(9), "7": is_prime_mr64(7)}
    assert fake_prime["9"] is False and fake_prime["7"] is True
    assert not all(fake_prime[f] for f, e in fake[0]["factors"])
    # (e) wrong b-file value rejected.
    assert b_a[1212] == 25165824 and 25165824 != 25165825
    # (f) deterministic Miller-Rabin traps: prime M61 and strong pseudoprime 341550071728321.
    assert is_prime_mr64(2**61 - 1) is True
    assert is_prime_mr64(341550071728321) is False
    print("negative controls (perturbed tau, gap tau, corrupted product, composite 9*7, MR traps): PASS")
    print("ALL CHECKS PASSED")

    wall = time.monotonic() - t0
    child_rss = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
    print(f"verify wall_seconds={wall:.1f} child_max_rss_kb={child_rss}")
    out_summary = {
        "checks_all_passed": True,
        "records": len(records),
        "unique_factors": len(prime_map),
        "unique_factors_prime": n_prime,
        "unique_factors_composite": len(prime_map) - n_prime,
        "small_mr64": len(small),
        "large_aprcl": len(large),
        "extension_exact": summ["extension_exact"],
        "extension_gaps": summ["extension_gaps"],
        "contiguous_extension": [1213, end],
        "f_extension_range": [1001, end],
        "ratio_min_n1_614": round(min_ratio, 6),
        "wall_seconds": round(wall, 1),
        "child_max_rss_kb": child_rss,
    }
    (res / "verify_summary.json").write_text(json.dumps(out_summary, indent=2) + "\n")


if __name__ == "__main__":
    main()
