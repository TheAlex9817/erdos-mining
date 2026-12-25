#!/usr/bin/env python3
"""Independent verification for the erdos/334 partial package.

Uses only the Python standard library and does not import or share code with
code/census334.c or code/make_certificates.py.  It checks:

1. OEIS snapshot consistency: A062241(k)=A045535(k-1) for k=1..29, and maps
   the next three candidate primes y=149,151,157 to A045535 indices 34,35,36.
2. Literal definition check for small primes y=1,2,3,5,7,11: computes G(y)
   directly from sums of two y-smooth positive integers and compares with the
   A062241 b-file.
3. A boundary positive control at A=1043702750999.
4. Explicit negative-pseudosquare certificates for M(149), M(151), M(157):
   recomputes roots r_q^2 = -M (mod q) for every odd prime q<=y and checks
   them against results/cert_y*.txt.
5. Reads results/census149_summary.txt and verifies it records a complete
   partial census with no non-representable integer, then independently
   re-verifies a deterministic sample of narrow integer windows from the
   searched range using a separate algorithm (Python big-int bitsets and
   trial-division smoothness testing, D=2^20 instead of the C code's D=2^21).
"""
import bisect
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def primes_upto(n):
    out = []
    for x in range(2, n + 1):
        ok = True
        d = 2
        while d * d <= x:
            if x % d == 0:
                ok = False
                break
            d += 1
        if ok:
            out.append(x)
    return out


def read_bfile(path):
    out = {}
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        a, b = line.split()
        out[int(a)] = int(b)
    return out


def is_smooth(x, primes):
    if x < 1:
        return False
    for p in primes:
        while x % p == 0:
            x //= p
        if x == 1:
            return True
    return x == 1


def smooth_list(limit, primes):
    """All positive integers <= limit with prime factors in primes, sorted."""
    out = []

    def rec(start, cur):
        out.append(cur)
        for j in range(start, len(primes)):
            p = primes[j]
            if cur > limit // p:
                break
            rec(j, cur * p)

    rec(0, 1)
    out.sort()
    return out


def literal_G(y):
    """G(y) by the literal definition, for small y."""
    primes = [p for p in primes_upto(y)]
    limit = 2000
    sm_list = smooth_list(limit, primes)
    sm = set(sm_list)
    for n in range(2, limit + 1):
        ok = False
        for a in sm_list:
            if a >= n:
                break
            if (n - a) in sm:
                ok = True
                break
        if not ok:
            return n
    raise RuntimeError("literal_G bound too small")


def smooth_in_window(A, B, L, M2):
    out = []
    for m in M2:
        if m >= B:
            break
        lo = (A + m - 1) // m
        hi = (B - 1) // m
        if lo <= hi:
            i = bisect.bisect_left(L, lo)
            j = bisect.bisect_right(L, hi)
            if i < j:
                out.extend(L[k] * m for k in range(i, j))
    out.sort()
    return out


def window_check(wbase, W, y, primes, L, M2, stats):
    """Independently verify every odd y-rough n in [wbase,wbase+W)."""
    D = 1 << 20              # deliberately different from census334's 2^21
    MARGIN = 1 << 28
    W = int(W)
    assert W % 2 == 0 and wbase % 2 == 0
    Wend = wbase + W
    Wbits = W // 2
    oddp = [p for p in primes if p > 2]
    Pbits = D // 2
    po = bytearray((Pbits + 7) // 8)
    pe = bytearray((Pbits + 7) // 8)
    for v in smooth_list(D - 1, primes):
        if v == 0:
            continue
        if v & 1:
            u = (v - 1) // 2
            if u < Pbits:
                po[u >> 3] |= 1 << (u & 7)
        else:
            u = v // 2
            if 0 < u < Pbits:
                pe[u >> 3] |= 1 << (u & 7)
    Podd = int.from_bytes(po, "little")
    Peven = int.from_bytes(pe, "little")
    del po, pe

    S = smooth_in_window(max(1, wbase - MARGIN), Wend, L, M2)
    lo = bisect.bisect_left(S, wbase - D + 1)
    hi = bisect.bisect_left(S, Wend)
    cover = 0
    shifts = 0
    for s in S[lo:hi]:
        o = s - wbase
        if o & 1:
            off = (o - 1) // 2
            P = Peven
        else:
            off = o // 2
            P = Podd
        if off >= 0:
            cover |= P << off
        else:
            cover |= P >> (-off)
        shifts += 1
    mask = (1 << Wbits) - 1
    cover &= mask
    unc = mask ^ cover

    U = H = walk_steps = lemma_b = resolved = 0
    examples = []
    while unc:
        lsb = unc & -unc
        i = lsb.bit_length() - 1
        unc ^= lsb
        n = wbase + 2 * i + 1
        U += 1
        if any(n % p == 0 for p in oddp):
            lemma_b += 1
            continue
        H += 1
        j = bisect.bisect_right(S, n - D) - 1
        s_min = max(0, n - MARGIN)
        found = False
        t_found = 0
        while j >= 0 and S[j] >= s_min:
            walk_steps += 1
            t = n - S[j]
            if is_smooth(t, primes):
                found = True
                t_found = t
                break
            j -= 1
        if not found:
            raise AssertionError(f"no representation found for y-rough n={n} in window base={wbase}")
        resolved += 1
        if len(examples) < 3:
            assert is_smooth(t_found, primes) and is_smooth(n - t_found, primes)
            examples.append((n, t_found, n - t_found))
    stats.append({
        "window": [wbase, Wend],
        "W": W,
        "shifts_D2_20": shifts,
        "U": U,
        "H": H,
        "lemma_B_skips": lemma_b,
        "walk_steps": walk_steps,
        "resolved": resolved,
        "examples": examples,
        "PASS": True,
    })
    return stats[-1]


def main():
    b45 = read_bfile(ROOT / "results" / "sources" / "b045535.txt")
    b62 = read_bfile(ROOT / "results" / "sources" / "b062241.txt")
    log = []
    log.append("== independent verification (stdlib Python) ==")

    # 1. OEIS consistency and mapping
    for k in range(1, 30):
        assert b62[k] == b45[k - 1], (k, b62[k], b45[k - 1])
    assert b62[0] == 3 and b62[29] == 2570169839
    mapping = {}
    for y in (149, 151, 157):
        ps = primes_upto(y)
        odd = [p for p in ps if p > 2]
        idx = len(odd)
        M = b45[idx]
        mapping[y] = (idx, M)
        log.append(f"frontier y={y}: odd_primes={idx} A045535[{idx}]={M} A062241[{idx+1}] candidate")
    log.append("PASS OEIS consistency k=1..29 and candidate mapping")

    # 2. literal small G values
    small_pairs = [(1, 0, 3), (2, 1, 7), (3, 2, 23), (5, 3, 71), (7, 4, 311), (11, 5, 479)]
    for y, k, expected in small_pairs:
        g = literal_G(y)
        assert g == expected == b62[k], (y, k, g, expected, b62[k])
    log.append("PASS literal G(y) for y=1,2,3,5,7,11 matches A062241 a(0..5)")

    # boundary positive control at the prior claimed frontier A = G(139)
    pr149 = primes_upto(149)
    A0 = 1043702750999
    assert 48374 + 1043702702625 == A0
    assert is_smooth(48374, pr149) and is_smooth(1043702702625, pr149)
    log.append("PASS boundary control A=1043702750999 = 48374 + 1043702702625 (both 149-smooth)")

    # 3. certificates
    for y, (idx, M) in mapping.items():
        assert M % 8 == 7
        odd = [p for p in primes_upto(y) if p > 2]
        expected_lines = [
            f"y={y}",
            f"index_in_A045535={idx}  # number of odd primes <= y",
            f"M={M}",
            f"M_mod_8={M % 8}",
            f"odd_primes={len(odd)}",
        ]
        for q in odd:
            r = next(r for r in range(1, q) if (r * r + M) % q == 0)
            assert (r * r + M) % q == 0 and r % q != 0
            expected_lines.append(f"q={q} r_q={r} check={(r * r + M) % q}")
        cert_path = ROOT / "results" / f"cert_y{y}.txt"
        assert cert_path.read_text().splitlines() == expected_lines, cert_path
        log.append(f"PASS certificate y={y}: M={M}, all {len(odd)} odd primes have explicit square roots of -M")

    # 4. census summary and independent window samples
    summ = ROOT / "results" / "census149_summary.txt"
    if not summ.exists():
        log.append("SKIP census summary absent (census not finished)")
        print("\n".join(log))
        return 3
    txt = summ.read_text()
    fields = {}
    for tok in txt.replace("\n", " ").split():
        if "=" in tok:
            a, b = tok.split("=", 1)
            fields[a] = b
    log.append("census summary: " + txt.strip().replace("\n", " | "))
    assert fields.get("A") == "1043702750999"
    assert fields.get("nonrep_count") == "0"
    assert fields.get("processed_up_to") == fields.get("B")
    B = int(fields["B"])
    A = int(fields["A"])
    max_t_arg = int(fields.get("max_t_arg", "0"))
    log.append(f"PASS census summary: full range [{A},{B}) processed, nonrep_count=0")

    # Build independent smooth lists up to B once.
    y = 149
    primes = primes_upto(y)
    split = 23
    smallp = [p for p in primes if p <= split]
    bigp = [p for p in primes if p > split]
    L = smooth_list(B, smallp)
    M2 = smooth_list(B, bigp)
    log.append(f"independent lists: L={len(L)} M2={len(M2)} (split at {split})")

    W = 1 << 18
    rng = random.Random(334)
    bases = [(A // W) * W]                    # aligned window overlapping boundary A
    bases.append(((B - W) // W) * W)          # last aligned window ending <= B
    if max_t_arg:
        bases.append((max_t_arg // W) * W)
    for _ in range(5):
        bases.append(rng.randrange(A // W, (B - W) // W + 1) * W)
    bases = sorted(set(b for b in bases if 0 <= b <= B - W))
    stats = []
    for b in bases:
        st = window_check(b, W, y, primes, L, M2, stats)
        log.append(f"PASS window [{b},{b+W}): shifts={st['shifts_D2_20']} U={st['U']} H={st['H']} "
                   f"lemmaB={st['lemma_B_skips']} walk={st['walk_steps']} resolved={st['resolved']}")
        if st["examples"]:
            n0, a0, b0 = st["examples"][0]
            log.append(f"  example n={n0} = {a0} + {b0} (both 149-smooth)")
    log.append(f"PASS independent window samples: {len(stats)} windows, {len(stats)*W} integers")

    out = {
        "status": "PASS",
        "mapping": {str(k): {"index": v[0], "M": v[1]} for k, v in mapping.items()},
        "census": fields,
        "window_stats": stats,
    }
    (ROOT / "results" / "independent_verify_result.json").write_text(json.dumps(out, indent=2) + "\n")
    log.append("ALL INDEPENDENT CHECKS PASSED")
    print("\n".join(log))
    return 0


if __name__ == "__main__":
    sys.exit(main())
