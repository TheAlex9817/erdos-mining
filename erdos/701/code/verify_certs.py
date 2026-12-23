#!/usr/bin/env python3
"""Independent verifier for the Erdos #701 certificates produced by finder.cpp.

Re-implements everything from scratch in Python (no shared code with the C++):
  * down-set property of every listed family,
  * the witness intersecting family (subset of F, pairwise non-disjoint,
    including a = b, size m),
  * the partition certificate (groups of pairwise disjoint members covering F,
    one group per unit of m, so m <= number of groups),
  * star sizes,
  * the claim  m <= max_x |F_x|  for every class,
  * completeness: sum of orbit counts = Dedekind numbers,
  * for n <= 5: full independent enumeration of all down-sets and comparison
    of the isomorphism-class lists,
  * for n = 6: random labelled down-sets (from an independent enumeration)
    canonicalise into the certified class list, and orbit counts of sampled
    classes match 720/|stabiliser|.

--self-test plants a violation (m+1 with the old witness/partition) and a
non-down-set family and requires rejection.
"""
import sys
import random
import itertools
from collections import Counter

DEDEKIND = {0: 2, 1: 3, 2: 6, 3: 20, 4: 168, 5: 7581, 6: 7828354}


def submasks(S):
    out = []
    T = S
    while True:
        out.append(T)
        if T == 0:
            break
        T = (T - 1) & S
    return out


SUBMASK_MASK = {n: [sum(1 << T for T in submasks(S)) for S in range(1 << n)] for n in range(7)}


def is_downset(F, n):
    for A in range(1 << n):
        if F >> A & 1:
            if F & SUBMASK_MASK[n][A] != SUBMASK_MASK[n][A]:
                return False
    return True


def members(F):
    return [A for A in range(F.bit_length()) if F >> A & 1]


def pairwise_disjoint(group):
    or_ = 0
    s = 0
    for A in group:
        or_ |= A
        s += bin(A).count("1")
    return s == bin(or_).count("1") and len(set(group)) == len(group)


def intersecting(fam):
    fam = list(fam)
    for i, A in enumerate(fam):
        if A == 0:
            return False
        for B in fam[i:]:
            if A & B == 0:
                return False
    return True


def max_star(F, n):
    return max(sum(1 for A in members(F) if A >> x & 1) for x in range(n))


def parse(line):
    f = line.split()
    assert len(f) == 9, f"bad field count: {line!r}"
    n = int(f[0])
    mask = int(f[1], 16)
    size = int(f[2])
    m = int(f[3])
    star = int(f[4])
    xstar = int(f[5])
    wit = [] if f[6] == "-" else [int(t) for t in f[6].split(",")]
    part = None if f[7] == "-" else [[int(t) for t in g.split(",")] for g in f[7].split(";")]
    count = int(f[8])
    return dict(n=n, mask=mask, size=size, m=m, star=star, xstar=xstar,
                wit=wit, part=part, count=count, raw=line)


def check_line(d, n_expected=None, self_test=False):
    n, F, m = d["n"], d["mask"], d["m"]
    if n_expected is not None:
        assert n == n_expected
    mem = members(F)
    # 1. down-set
    assert is_downset(F, n), f"not a down-set: {d['raw']}"
    # 2. size
    assert d["size"] == len(mem), f"size mismatch: {d['raw']}"
    # 3. witness
    w = d["wit"]
    assert len(w) == m, f"witness size != m: {d['raw']}"
    assert all(A in mem for A in w), f"witness not subset of F: {d['raw']}"
    assert intersecting(w), f"witness not intersecting: {d['raw']}"
    # 4. partition certificate
    if d["part"] is not None:
        flat = [A for g in d["part"] for A in g]
        nz = [A for A in mem if A]
        assert sorted(flat) == sorted(nz), f"partition does not cover F minus empty set exactly: {d['raw']}"
        for g in d["part"]:
            assert pairwise_disjoint(g), f"partition group not pairwise disjoint: {d['raw']}"
        assert len(d["part"]) == m, \
            f"partition has {len(d['part'])} groups but m = {m}: {d['raw']}"
        assert len(d["part"]) >= m, f"partition has fewer groups than m: {d['raw']}"
    # 5. stars
    star = max_star(F, n)
    assert star == d["star"], f"maxstar mismatch: {d['raw']} vs {star}"
    assert sum(1 for A in mem if A >> d["xstar"] & 1) == star, f"xstar wrong: {d['raw']}"
    # 6. the actual claim
    assert m <= star, f"CHVATAL VIOLATION: {d['raw']}"
    return True


# ---------- independent enumeration of all down-sets ------------------------
def enumerate_downsets(n):
    out = []
    N = 1 << n
    SM = SUBMASK_MASK[n]

    def gen(S, inc, exc):
        if S == N:
            out.append(inc)
            return
        if exc & SM[S]:
            gen(S + 1, inc, exc | (1 << S))
        else:
            gen(S + 1, inc | (1 << S), exc)
            gen(S + 1, inc, exc | (1 << S))

    gen(0, 0, 0)
    return out


def permutations(n):
    return list(itertools.permutations(range(n)))


def image(F, p, n):
    r = 0
    for A in range(1 << n):
        if F >> A & 1:
            t = 0
            for i in range(n):
                if A >> i & 1:
                    t |= 1 << p[i]
            r |= 1 << t
    return r


def canonical(F, perms, n):
    return min(image(F, p, n) for p in perms)


def main():
    base = sys.argv[1] if len(sys.argv) > 1 else "certs"
    self_test = "--self-test" in sys.argv

    classes = {}
    for n in range(1, 7):
        lines = [parse(l) for l in open(f"{base}/certs_n{n}.txt")]
        # basic certificate checks on every class
        for d in lines:
            check_line(d)
        masks = [d["mask"] for d in lines]
        assert len(set(masks)) == len(masks), "duplicate canonical masks"
        tot = sum(d["count"] for d in lines)
        assert tot == DEDEKIND[n], f"orbit count sum {tot} != Dedekind {DEDEKIND[n]} for n={n}"
        gaps = Counter(d["star"] - d["m"] for d in lines)
        classes[n] = masks
        print(f"n={n}: {len(lines)} classes, all certificates valid, "
              f"orbit counts sum to Dedekind({n})={DEDEKIND[n]}, star-m={dict(gaps)}")

    # full independent enumeration for n <= 5
    for n in range(1, 6):
        perms = permutations(n)
        allF = enumerate_downsets(n)
        assert len(allF) == DEDEKIND[n]
        canon = set()
        for F in allF:
            canon.add(canonical(F, perms, n))
        assert canon == set(classes[n]), f"class list mismatch at n={n}"
        print(f"n={n}: independent enumeration of {len(allF)} labelled down-sets "
              f"reproduces exactly the {len(canon)} certified isomorphism classes")

    # n = 6: sampled membership + orbit sizes
    n = 6
    perms = permutations(n)
    rng = random.Random(701)
    cert = {d["mask"]: d["count"] for d in map(parse, open(f"{base}/certs_n6.txt"))}
    # reservoir sample of 300 labelled down-sets without storing all 7828354
    sample = []
    seen = 0
    N = 1 << n
    SM = SUBMASK_MASK[n]

    def gen_sample(S, inc, exc):
        nonlocal seen
        if S == N:
            seen += 1
            if len(sample) < 300:
                sample.append(inc)
            else:
                j = rng.randrange(seen)
                if j < 300:
                    sample[j] = inc
            return
        if exc & SM[S]:
            gen_sample(S + 1, inc, exc | (1 << S))
        else:
            gen_sample(S + 1, inc | (1 << S), exc)
            gen_sample(S + 1, inc, exc | (1 << S))

    gen_sample(0, 0, 0)
    assert seen == DEDEKIND[6]
    if True:
        for F in sample:
            c = canonical(F, perms, n)
            assert c in cert, "sampled down-set canonicalises outside the class list"
            stab = sum(1 for p in perms if image(c, p, n) == c)
            assert 720 % stab == 0
            assert cert[c] == 720 // stab, f"orbit count mismatch for {c:x}: {cert[c]} vs {720//stab}"
        print(f"n=6: 300 random labelled down-sets canonicalise into the certified list; "
              f"sampled orbit counts match 720/|stabiliser|")

    if self_test:
        # planted violations must be rejected
        lines = [parse(l) for l in open(f"{base}/certs_n6.txt") if int(l.split()[3]) > 0]
        d = lines[0]
        bad = dict(d, m=d["m"] + 1)
        try:
            check_line(bad, self_test=True)
            raise SystemExit("SELF-TEST FAILED: inflated m was accepted")
        except AssertionError:
            pass
        # non-down-set family must be rejected: {1,2,3 missing but 123 present}
        F = (1 << 0b111) | (1 << 0b011)
        bad2 = dict(n=3, mask=F, size=2, m=1, star=1, xstar=0, wit=[0b011], part=None, count=1, raw="planted")
        try:
            check_line(bad2, self_test=True)
            raise SystemExit("SELF-TEST FAILED: non-down-set was accepted")
        except AssertionError:
            pass
        # negative control: the conjecture itself fails without down-closure
        Fneg = sum(1 << A for A in [0b111, 0b11001, 0b101010, 0b110100])  # 123,145,246,356
        mem = members(Fneg)
        m = 4
        star = max_star(Fneg, 3)
        assert intersecting(mem) and m > star, "negative control broken"
        print("self-test: planted inflated m rejected, non-down-set rejected, "
              f"negative control (4 pairwise-intersecting triples) has m=4 > star={star}")
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
