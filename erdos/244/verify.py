#!/usr/bin/env python3
"""Independent verification for Erdős problem #244 (p + 2^k census)."""
import hashlib
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
N = 10_000_000

EXPECTED = {
    2: {"all": 4757267, "odd": 421863},
    3: {"all": 6487650, "odd": 4999985},
}

def sieve_primes(n):
    comp = bytearray(n + 1)
    i = 2
    while i * i <= n:
        if not comp[i]:
            step = i
            start = i * i
            comp[start:n+1:step] = b"\x01" * (((n - start) // step) + 1)
        i += 1
    return [i for i in range(2, n + 1) if not comp[i]]

def mark_representable(base, n, primes):
    powers = [1]
    while powers[-1] * base <= n:
        powers.append(powers[-1] * base)
    rep = bytearray(n + 1)
    for p in primes:
        for q in powers:
            v = p + q
            if v > n:
                break
            rep[v] = 1
    return rep, powers

def verify_base(base, check_lists=False):
    print(f"== base {base} ==")
    primes = sieve_primes(N)
    rep, powers = mark_representable(base, N, primes)
    counts = {"all": 0, "odd": 0}
    ok = True
    # Stream-compare list files for base 2.
    all_path = os.path.join(ROOT, "results", "nonrepresentable_p2_1e7.txt")
    odd_path = os.path.join(ROOT, "results", "nonrepresentable_odd_p2_1e7.txt")
    if base == 2 and check_lists:
        with open(all_path, "r", encoding="ascii") as fa, open(odd_path, "r", encoding="ascii") as fo:
            for n in range(1, N + 1):
                if rep[n]:
                    continue
                counts["all"] += 1
                if n & 1:
                    counts["odd"] += 1
                line = fa.readline()
                if not line or int(line) != n:
                    print(f"FAIL all list at n={n}: got {line!r}")
                    ok = False
                    break
                if n & 1:
                    line2 = fo.readline()
                    if not line2 or int(line2) != n:
                        print(f"FAIL odd list at n={n}: got {line2!r}")
                        ok = False
                        break
            if ok:
                if fa.readline():
                    print("FAIL: extra lines in all list")
                    ok = False
                if fo.readline():
                    print("FAIL: extra lines in odd list")
                    ok = False
    else:
        for n in range(1, N + 1):
            if not rep[n]:
                counts["all"] += 1
                if n & 1:
                    counts["odd"] += 1

    for key in ("all", "odd"):
        exp = EXPECTED[base][key]
        got = counts[key]
        status = "PASS" if got == exp else "FAIL"
        print(f"  {key}: got={got} expected={exp} {status}")
        if got != exp:
            ok = False

    # OEIS prefix check for base 2.
    if base == 2:
        oeis_path = os.path.join(ROOT, "logs", "snapshots", "oeis_b006285.txt")
        if os.path.exists(oeis_path):
            expected_oeis = []
            with open(oeis_path, "r", encoding="ascii") as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    parts = line.split()
                    if len(parts) == 2:
                        expected_oeis.append(int(parts[1]))
            # Compare first min(10000, len) odd nonrepresentable values.
            ours = []
            with open(odd_path, "r", encoding="ascii") as f:
                for idx, line in enumerate(f):
                    if idx >= len(expected_oeis):
                        break
                    ours.append(int(line))
            if ours == expected_oeis[:len(ours)]:
                print(f"  OEIS prefix: PASS ({len(ours)} terms)")
            else:
                print("  OEIS prefix: FAIL")
                ok = False
        else:
            print("  OEIS snapshot missing; skipped")

    return ok

def check_manifest():
    manifest = os.path.join(ROOT, "manifest.sha256")
    if not os.path.exists(manifest):
        print("manifest.sha256 missing; skipped")
        return True
    print("== manifest.sha256 ==")
    r = subprocess.run(["sha256sum", "-c", "manifest.sha256"], cwd=ROOT,
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    print(r.stdout.strip())
    return r.returncode == 0

def main():
    overall = True
    overall = verify_base(2, check_lists=True) and overall
    overall = verify_base(3, check_lists=False) and overall
    overall = check_manifest() and overall
    print("OVERALL:", "PASS" if overall else "FAIL")
    return 0 if overall else 1

if __name__ == "__main__":
    sys.exit(main())
EOF