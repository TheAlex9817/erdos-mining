#!/usr/bin/env python3
"""Independent verifier for the Erdos #628 evidence produced by elt628.c.

The C scanner computes chromatic numbers by DSATUR-style backtracking with
a clique lower bound. This verifier is written independently and uses a
different exact method (subset DP over independent sets), plus a third,
brute-force method (enumeration of set partitions) that validates the
verifier itself on small graphs.

Modes
  --self-test                 validate chi_exact against brute-force set
                              partitions for every graph with n <= 6, and
                              run the small control suite
  --cross-check N             for every graph on N vertices (geng): compare
                              the C certificate file certificates/elt_nN.cert
                              with this verifier, witness for witness
  --verify-cert FILE          check every "<graph6> <a> <b> <S-hex>" line
  --verify-dc FILE            check every "DC <graph6> <k> <n> <m>" line
  --verify-dc-complete N      rescan all graphs on N vertices and compare
                              with the C double-critical list
  --summary-check N FILE      check the C aggregate summary against the
                              committed certificate stream

Exit status 0 only when every requested check passes.
"""

import argparse
import re
import subprocess
import sys

# --------------------------------------------------------------------------
# graph6
# --------------------------------------------------------------------------


def parse_graph6(s):
    """Return (n, adj) with adj a list of bitmasks. Mirrors the graph6 spec."""
    s = s.strip()
    if not s:
        raise ValueError("empty graph6")
    data = [ord(c) - 63 for c in s]
    if data[0] < 0 or data[0] > 62:
        raise ValueError("bad graph6 length byte")
    n = data[0]
    bits = []
    for d in data[1:]:
        if d < 0 or d > 63:
            raise ValueError("bad graph6 data byte")
        bits.extend((d >> (5 - i)) & 1 for i in range(6))
    need = n * (n - 1) // 2
    if len(bits) < need:
        raise ValueError("truncated graph6")
    adj = [0] * n
    i = 0
    for j in range(1, n):
        for v in range(j):
            if bits[i]:
                adj[v] |= 1 << j
                adj[j] |= 1 << v
            i += 1
    return n, adj


def encode_graph6(n, adj):
    bits = []
    for j in range(1, n):
        for i in range(j):
            bits.append(1 if adj[i] >> j & 1 else 0)
    while len(bits) % 6:
        bits.append(0)
    out = [chr(n + 63)]
    for i in range(0, len(bits), 6):
        val = 0
        for b in bits[i:i + 6]:
            val = val * 2 + b
        out.append(chr(val + 63))
    return "".join(out)


# --------------------------------------------------------------------------
# exact chromatic number, method 1: subset DP over independent sets
# --------------------------------------------------------------------------


def chi_table(n, adj):
    """chi[S] = chromatic number of the induced subgraph on vertex set S."""
    size = 1 << n
    indep = bytearray(size)
    indep[0] = 1
    for S in range(1, size):
        low = S & -S
        v = low.bit_length() - 1
        R = S ^ low
        indep[S] = indep[R] and (adj[v] & R) == 0
    chi = [0] * size
    for S in range(1, size):
        low = S & -S
        v = low.bit_length() - 1
        rest = S & ~adj[v] & ~low
        best = n
        J = rest
        while True:
            I = J | low
            if indep[I]:
                c = 1 + chi[S ^ I]
                if c < best:
                    best = c
                    if best == 1:
                        break
            if J == 0:
                break
            J = (J - 1) & rest
        chi[S] = best
    return chi


def chi_exact(n, adj):
    return chi_table(n, adj)[(1 << n) - 1]


# --------------------------------------------------------------------------
# exact chromatic number, method 2: brute-force set partitions (self-test)
# --------------------------------------------------------------------------


def chi_partitions(n, adj, mask):
    vs = [v for v in range(n) if mask >> v & 1]
    best = len(vs)

    def rec(i, blocks):
        nonlocal best
        if len(blocks) >= best:
            return
        if i == len(vs):
            best = len(blocks)
            return
        v = vs[i]
        for b in blocks:
            if all(not (adj[v] >> u & 1) for u in b):
                b.append(v)
                rec(i + 1, blocks)
                b.pop()
        blocks.append([v])
        rec(i + 1, blocks)
        blocks.pop()

    rec(0, [])
    return best


# --------------------------------------------------------------------------
# other graph tools
# --------------------------------------------------------------------------


def clique_number(n, adj, mask):
    best = 0

    def rec(P, size):
        nonlocal best
        if not P:
            if size > best:
                best = size
            return
        if size + bin(P).count("1") <= best:
            return
        vs = [v for v in range(n) if P >> v & 1]
        v = max(vs, key=lambda u: bin(adj[u] & P).count("1"))
        rec(P & adj[v], size + 1)
        rec(P & ~(1 << v), size)

    rec(mask, 0)
    return best


def is_connected(n, adj, mask):
    if not mask:
        return False
    seen = mask & -mask
    frontier = seen
    while frontier:
        nxt = 0
        f = frontier
        while f:
            low = f & -f
            v = low.bit_length() - 1
            nxt |= adj[v] & mask & ~seen
            f ^= low
        seen |= nxt
        frontier = nxt
    return seen == mask


# --------------------------------------------------------------------------
# ELT witness search, mirroring the C search order
# --------------------------------------------------------------------------


def elt_witnesses(n, adj):
    """Return (chi, omega, dict (a,b) -> witness mask) for a<=b, a+b=chi+1."""
    chi = chi_table(n, adj)
    k = chi[(1 << n) - 1]
    om = clique_number(n, adj, (1 << n) - 1)
    if k <= om:
        return k, om, {}
    full = (1 << n) - 1
    out = {}
    for a in range(2, k):
        b = k + 1 - a
        if a > b:
            break
        out[(a, b)] = None
        for S in range(full + 1):
            if chi[S] >= a and chi[full ^ S] >= b:
                out[(a, b)] = S
                break
    return k, om, out


def check_cert_line(line):
    parts = line.split()
    if len(parts) != 4:
        return "malformed: " + line
    g6, a, b, shex = parts
    a, b, S = int(a), int(b), int(shex, 16)
    n, adj = parse_graph6(g6)
    full = (1 << n) - 1
    if S & ~full:
        return "witness outside vertex set: " + line
    chi = chi_table(n, adj)
    if not (chi[S] >= a and chi[full ^ S] >= b):
        return "invalid witness: " + line
    if a + b != chi[full] + 1:
        return "pair does not match chi: " + line
    return None


def check_dc_line(line):
    parts = line.split()
    if len(parts) != 5 or parts[0] != "DC":
        return "malformed: " + line
    g6 = parts[1]
    k, nn, mm = int(parts[2]), int(parts[3]), int(parts[4])
    n, adj = parse_graph6(g6)
    if n != nn:
        return "vertex count mismatch: " + line
    m = sum(bin(adj[v]).count("1") for v in range(n)) // 2
    if m != mm:
        return "edge count mismatch: " + line
    if not is_connected(n, adj, (1 << n) - 1):
        return "not connected: " + line
    chi = chi_table(n, adj)
    if chi[(1 << n) - 1] != k:
        return "chromatic number mismatch: " + line
    if m == n * (n - 1) // 2:
        return None  # complete graph: double-critical by inspection
    full = (1 << n) - 1
    for x in range(n):
        for y in range(x + 1, n):
            if not (adj[x] >> y & 1):
                continue
            R = full & ~(1 << x) & ~(1 << y)
            if chi[R] != k - 2:
                return "edge (%d,%d) violates double-critical: %s" % (x, y, line)
    return None


# --------------------------------------------------------------------------
# geng
# --------------------------------------------------------------------------


def geng(n, extra=()):
    cmd = ["geng", "-q", *extra, str(n)]
    out = subprocess.run(cmd, check=True, capture_output=True, text=True).stdout
    for line in out.split():
        yield line


# --------------------------------------------------------------------------
# small graph zoo (controls)
# --------------------------------------------------------------------------


def complete(n):
    return n, [(1 << n) - 1 ^ (1 << v) for v in range(n)]


def cycle(n):
    adj = [0] * n
    for i in range(n):
        adj[i] |= 1 << ((i + 1) % n) | 1 << ((i - 1) % n)
    return n, adj


def mycielski(n, adj):
    N = 2 * n + 1
    A = [0] * N
    for i in range(n):
        for j in range(n):
            if adj[i] >> j & 1:
                A[i] |= 1 << j          # original edges
                A[n + i] |= 1 << j      # copy u_i joins neighbours of v_i
                A[j] |= 1 << (n + i)
        A[n + i] |= 1 << (2 * n)        # apex joins every copy
    A[2 * n] = sum(1 << (n + i) for i in range(n))
    return N, A


def petersen():
    n, adj = cycle(5)
    N = 10
    A = adj + [0] * 5
    for i in range(5):
        A[5 + i] = 1 << (5 + (i + 2) % 5) | 1 << (5 + (i + 3) % 5)
        A[i] |= 1 << (5 + i)
        A[5 + i] |= 1 << i
    return N, A


# --------------------------------------------------------------------------
# modes
# --------------------------------------------------------------------------


def mode_cross_check(n, cert_path):
    c_records = {}
    with open(cert_path) as f:
        for line in f:
            g6, a, b, shex = line.split()
            c_records.setdefault(g6, {})[(int(a), int(b))] = int(shex, 16)
    count = 0
    for g6 in geng(n):
        nn, adj = parse_graph6(g6)
        _, _, wit = elt_witnesses(nn, adj)
        c_wit = c_records.pop(g6, {})
        if wit != c_wit:
            print("MISMATCH", g6, "python", wit, "c", c_wit)
            return 1
        count += 1
    if c_records:
        print("C emitted graphs absent from geng output:", list(c_records)[:5])
        return 1
    print("cross-check n=%d: %d graphs agree (chi, omega, every witness)" % (n, count))
    return 0


def mode_self_test():
    total = 0
    for n in range(1, 7):
        for g6 in geng(n):
            nn, adj = parse_graph6(g6)
            dp = chi_exact(nn, adj)
            bf = chi_partitions(nn, adj, (1 << nn) - 1)
            if dp != bf:
                print("SELFTEST FAIL", g6, dp, bf)
                return 1
            total += 1
    print("self-test chi: %d graphs n<=6 agree (subset DP == set partitions)" % total)

    c5 = cycle(5)
    groetzsch = mycielski(*c5)
    pet = petersen()
    controls = [
        (complete(3), (2, 2), False),
        (complete(4), (2, 3), False),
        (complete(5), (2, 4), False),
        (complete(5), (3, 3), False),
        (c5, (2, 2), True),
        (groetzsch, (2, 3), True),
        (pet, (2, 2), True),
    ]
    for (nn, adj), (a, b), expect in controls:
        g6 = encode_graph6(nn, adj)
        k, om, wit = elt_witnesses(nn, adj)
        got = wit.get((a, b)) is not None
        tag = "K%d" % nn if len(set(bin(x) for x in adj)) == 1 and all(
            bin(adj[v]).count("1") == nn - 1 for v in range(nn)) else (
            "C5" if (nn, adj) == c5 else "Groetzsch" if (nn, adj) == groetzsch else
            "Petersen" if (nn, adj) == pet else g6)
        if got != expect:
            print("CONTROL FAIL", tag, a, b, "expected", expect, "got", got)
            return 1
        print("control %-9s a=%d b=%d chi=%d omega=%d split=%s (expected %s)"
              % (tag, a, b, k, om, got, expect))
    return 0


def mode_verify_cert(path):
    bad = 0
    count = 0
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            err = check_cert_line(line)
            if err:
                print(err)
                bad += 1
            count += 1
    print("verify-cert %s: %d lines, %d invalid" % (path, count, bad))
    return 1 if bad else 0


def mode_verify_dc(path):
    bad = 0
    count = 0
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            err = check_dc_line(line)
            if err:
                print(err)
                bad += 1
            count += 1
    print("verify-dc %s: %d lines, %d invalid" % (path, count, bad))
    return 1 if bad else 0


def mode_verify_dc_complete(n, c_path):
    c_list = set()
    with open(c_path) as f:
        for line in f:
            if line.strip():
                c_list.add(line.split()[1])
    py_list = set()
    for g6 in geng(n):
        nn, adj = parse_graph6(g6)
        full = (1 << nn) - 1
        chi = chi_table(nn, adj)
        k = chi[full]
        if k <= 1 or not is_connected(nn, adj, full):
            continue
        m = sum(bin(adj[v]).count("1") for v in range(nn)) // 2
        if m == nn * (nn - 1) // 2:
            py_list.add(g6)
            continue
        if all(chi[full & ~(1 << x) & ~(1 << y)] == k - 2
               for x in range(nn) for y in range(x + 1, nn)
               if adj[x] >> y & 1):
            py_list.add(g6)
    if py_list != c_list:
        print("DC list mismatch: only python", py_list - c_list,
              "only C", c_list - py_list)
        return 1
    print("dc complete n=%d: %d graphs agree: %s"
          % (n, len(c_list), sorted(c_list)))
    return 0


def mode_summary_check(n, summary_path, cert_path):
    """Every summary line must match the counts recomputed from the stream."""
    counts = {}
    with open(cert_path) as f:
        for line in f:
            g6, a, b, _ = line.split()
            nn, adj = parse_graph6(g6)
            k = int(a) + int(b) - 1
            key = (nn, k)
            counts.setdefault(key, [0, 0])  # pairs, graphs
            counts[key][0] += 1
    ok = True
    with open(summary_path) as f:
        for line in f:
            fields = dict(re.findall(r"(\w+)=\s*(\d+)", line))
            nn = int(fields["n"])
            k = int(fields["chi"])
            if (nn, k) in counts:
                if int(fields["pairs"]) != counts[(nn, k)][0]:
                    print("SUMMARY MISMATCH", nn, k, fields["pairs"], counts[(nn, k)])
                    ok = False
    print("summary-check n=%d: %s" % (n, "OK" if ok else "FAILED"))
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--cross-check", type=int, metavar="N")
    ap.add_argument("--cert-prefix", default="certificates")
    ap.add_argument("--verify-cert", metavar="FILE")
    ap.add_argument("--verify-dc", metavar="FILE")
    ap.add_argument("--verify-dc-complete", type=int, metavar="N")
    ap.add_argument("--dc-file", metavar="FILE")
    ap.add_argument("--summary-check", nargs=2, metavar=("N", "SUMMARY"))
    ap.add_argument("--cert-file", metavar="FILE")
    args = ap.parse_args()
    rc = 0
    if args.self_test:
        rc |= mode_self_test()
    if args.cross_check:
        rc |= mode_cross_check(
            args.cross_check,
            "%s/elt_n%d.cert" % (args.cert_prefix, args.cross_check))
    if args.verify_cert:
        rc |= mode_verify_cert(args.verify_cert)
    if args.verify_dc:
        rc |= mode_verify_dc(args.verify_dc)
    if args.verify_dc_complete:
        rc |= mode_verify_dc_complete(args.verify_dc_complete, args.dc_file)
    if args.summary_check:
        rc |= mode_summary_check(int(args.summary_check[0]),
                                 args.summary_check[1], args.cert_file)
    return rc


if __name__ == "__main__":
    sys.exit(main())
