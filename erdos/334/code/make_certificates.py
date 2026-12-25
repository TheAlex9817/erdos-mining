#!/usr/bin/env python3
"""Generate explicit negative-pseudosquare certificates for y = 149, 151, 157.

For each y, take M = A045535(pi(y)-1) from the OEIS b-file snapshot, check
M == 7 (mod 8), and for every odd prime q <= y find an explicit r_q with
r_q^2 == -M (mod q).  Lemma A (see README.md) then proves that M is not a
sum of two positive y-smooth integers, so G(y) <= M.
"""
import sys
from pathlib import Path


def primes_upto(n: int):
    return [p for p in range(2, n + 1) if all(p % d for d in range(2, int(p ** 0.5) + 1))]


def read_bfile(path: Path):
    out = {}
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        a, b = line.split()
        out[int(a)] = int(b)
    return out


def main():
    root = Path(__file__).resolve().parent.parent
    bf = read_bfile(root / "results" / "sources" / "b045535.txt")
    for y in (149, 151, 157):
        ps = primes_upto(y)
        odd = [p for p in ps if p > 2]
        idx = len(odd)
        M = bf[idx]
        assert M % 8 == 7, (y, M)
        lines = [
            f"y={y}",
            f"index_in_A045535={idx}  # number of odd primes <= y",
            f"M={M}",
            f"M_mod_8={M % 8}",
            f"odd_primes={len(odd)}",
        ]
        for q in odd:
            r = next(r for r in range(1, q) if (r * r + M) % q == 0)
            assert r * r % q == (-M) % q
            assert r % q != 0
            lines.append(f"q={q} r_q={r} check={(r * r + M) % q}")
        out = root / "results" / f"cert_y{y}.txt"
        out.write_text("\n".join(lines) + "\n")
        print(f"wrote {out.name}: y={y} index={idx} M={M} roots={len(odd)} ok")


if __name__ == "__main__":
    sys.exit(main())
