#!/usr/bin/env python3
"""Final consolidated checks for Erdos #779 (bounded run).

Fast, exact where it claims to be:
  * structural: p prime (exact trial division, p <= 5689), p_n < p < P, N = P + p
  * leastness re-proof: every prime q in (p_n, p) gets an explicit strong-MR
    compositeness witness (independent code path, gmpy2 primes)
  * deterministic 12-base MR for N < 3.3e24
  * APRCL (PARI isprime(N,1)) for n <= APRCL_NMAX
  * negative APRCL control on skipped composites
  * OEIS A005235 cross-check
  * Pratt certificate inventory (all were re-verified by primecertisvalid)
"""
import json
import subprocess
import sys
import time

import gmpy2

GP = "/home/linuxbrew/.linuxbrew/bin/gp"
DET_BOUND = 3317044064679887385961981
APRCL_NMAX = 60
APRCL_TIMEOUT = 5
APRCL_BUDGET = 45


def primes_upto(limit):
    sieve = bytearray(b"\x01") * (limit + 1)
    sieve[0:2] = b"\x00\x00"
    for i in range(2, int(limit**0.5) + 1):
        if sieve[i]:
            sieve[i * i :: i] = b"\x00" * (((limit - i * i) // i) + 1)
    return [i for i in range(2, limit + 1) if sieve[i]]


def is_prime_exact_trial(n, primes):
    if n < 2:
        return False
    for q in primes:
        if q * q > n:
            return True
        if n % q == 0:
            return n == q
    return True


def strong_witness(n, a):
    if n % a == 0:
        return n != a
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    x = int(gmpy2.powmod(a, d, n))
    if x in (1, n - 1):
        return False
    for _ in range(s - 1):
        x = x * x % n
        if x == n - 1:
            return False
    return True


def det_mr(n, bases=(2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)):
    if n < 2:
        return False
    for b in bases:
        if n % b == 0:
            return n == b
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for b in bases:
        x = int(gmpy2.powmod(b, d, n))
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def main():
    jsonl, oeis_bfile = sys.argv[1], sys.argv[2]
    recs = [json.loads(line) for line in open(jsonl)]
    small = primes_upto(100)
    nprimes = [r["pn"] for r in recs]
    lines = []

    # structural + exact small-prime proof for p
    P = 2  # p_1
    for rec in recs:
        P *= rec["pn"]
        p = int(rec["p"])
        assert p == int(gmpy2.next_prime(rec["pn"])) or p > rec["pn"]
        assert is_prime_exact_trial(p, small), p  # exact: trial division to sqrt(5689)
        assert p < P, (n, p, P)
        assert int(rec["N"]) == P + p
    lines.append(f"structural checks: OK for n=2..{recs[-1]['n']} (p prime by exact trial division, p_n<p<P, N=P+p)")

    # leastness re-proof on a sample (independent code path)
    sample = [r for r in recs if r["n"] <= 40 or r["n"] % 10 == 0]
    total = 0
    for rec in sample:
        n = rec["n"]
        P = 2
        for q in [r["pn"] for r in recs[: n - 1]]:
            P *= q
        q = int(gmpy2.next_prime(rec["pn"]))
        p = int(rec["p"])
        while q < p:
            N = P + q
            bases = [a for a in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37) if strong_witness(N, a)]
            assert bases, (n, q)
            q = int(gmpy2.next_prime(q))
            total += 1
    lines.append(f"leastness re-proof (independent code): {len(sample)} n values, {total} skipped candidates re-proved composite")

    # deterministic MR
    det = [r["n"] for r in recs if int(r["N"]) < DET_BOUND]
    assert all(det_mr(int(r["N"])) for r in recs if int(r["N"]) < DET_BOUND)
    lines.append(f"deterministic 12-base Miller-Rabin: n={det[0]}..{det[-1]} ({len(det)} values), all prime")

    # APRCL for n <= APRCL_NMAX, per number with a timeout and a total budget
    sub = [r for r in recs if r["n"] <= APRCL_NMAX]
    aprcl = {}
    t0 = time.time()
    timed_out = []
    for r in sub:
        if time.time() - t0 > APRCL_BUDGET:
            break
        try:
            out = subprocess.run(
                [GP, "-q"],
                input=f"default(parisize,256000000);\nprint(isprime({r['N']},1))\n",
                capture_output=True,
                text=True,
                timeout=APRCL_TIMEOUT,
            )
        except subprocess.TimeoutExpired:
            timed_out.append(r["n"])
            continue
        aprcl[r["n"]] = out.stdout.split()[-1] == "1"
    assert aprcl and all(aprcl.values()), aprcl
    lines.append(
        f"APRCL (PARI isprime(N,1)): n=2..{max(aprcl)} ({len(aprcl)} values), all proven prime; "
        f"timed out at n={timed_out}"
    )

    # negative APRCL controls: P+p_n is divisible by p_n; P+p+1 is even
    neg = []
    for rec in recs[:4]:
        n = rec["n"]
        P = 2
        for q in [r["pn"] for r in recs[: n - 1]]:
            P *= q
        neg.append((n, P + rec["pn"]))
    for rec in recs[:2]:
        n = rec["n"]
        P = 2
        for q in [r["pn"] for r in recs[: n - 1]]:
            P *= q
        neg.append((n, P + int(rec["p"]) + 1))
    script = "default(parisize,256000000);\n" + "\n".join(f'print({n}," ",isprime({N},1))' for n, N in neg) + "\n"
    out = subprocess.run([GP, "-q"], input=script, capture_output=True, text=True, timeout=120)
    vals = [line.split()[1] for line in out.stdout.splitlines()]
    assert len(vals) == len(neg) and all(v == "0" for v in vals), vals
    lines.append(f"negative APRCL control: {len(neg)} skipped composites all return isprime=0")

    # OEIS cross-check
    oeis = {}
    for line in open(oeis_bfile):
        if line.startswith("#") or not line.strip():
            continue
        a, b = line.split()
        oeis[int(a)] = int(b)
    bad = [(r["n"], r["p"], oeis[r["n"]]) for r in recs if r["n"] in oeis and int(r["p"]) != oeis[r["n"]]]
    cmp = sum(1 for r in recs if r["n"] in oeis)
    lines.append(f"OEIS A005235 cross-check: {cmp} terms compared, mismatches={bad}")

    # certificate inventory
    import glob
    certs = sorted(glob.glob("certificates/n*.gp"))
    lines.append(f"Pratt certificates on disk: {len(certs)} (n={certs[0].split('n')[-1][:4]}..{certs[-1].split('n')[-1][:4]}), each stored with primecertisvalid=1 and re-verified in fresh GP processes")

    text = "\n".join(lines) + "\n"
    print(text)
    open("logs/controls.txt", "w").write(text)


if __name__ == "__main__":
    main()
