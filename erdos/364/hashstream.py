#!/usr/bin/env python3
"""Hash a stream of little-endian uint64 values (the canonical powerful-number
stream) with SHA-256 checkpoints at powers of ten.

Reads stdin as raw bytes, 8 per value, strictly increasing (checked here).
Prints, for every 10^k reached,
    sha256 10^k: <hex digest of all values <= 10^k>
then
    count: <number of values>
    sha256 final: <hex digest of the whole stream>

This is the hash oracle shared by the C merge search (search.c) and the
independent direct sieve (verify_sieve.c); both emit the same canonical
encoding, so their digests are directly comparable.
"""
import hashlib
import sys

CHUNK = 1 << 26  # 64 MiB


def val(buf, i):
    return int.from_bytes(buf[8 * i:8 * i + 8], "little")


def main():
    h = hashlib.sha256()
    count = 0
    threshold = 10
    exp = 1
    stdin = sys.stdin.buffer
    prev_last = None
    while True:
        buf = stdin.read(CHUNK)
        if not buf:
            break
        if len(buf) % 8:
            sys.exit("error: stream length is not a multiple of 8 bytes")
        n = len(buf) // 8
        if prev_last is not None and val(buf, 0) <= prev_last:
            sys.exit(f"error: stream not strictly increasing: {prev_last} then {val(buf, 0)}")
        prev_last = val(buf, n - 1)
        # checkpoints strictly before this chunk
        while threshold < val(buf, 0):
            print(f"sha256 10^{exp}: {h.hexdigest()}")
            threshold *= 10
            exp += 1
        pos = 0  # value index inside buf
        while pos < n:
            if val(buf, n - 1) <= threshold:
                h.update(buf[8 * pos:])
                count += n - pos
                if val(buf, n - 1) == threshold:
                    print(f"sha256 10^{exp}: {h.hexdigest()}")
                    threshold *= 10
                    exp += 1
                pos = n
                break
            # threshold is inside buf[pos:n): binary search first index > threshold
            lo, hi = pos, n
            while lo < hi:
                mid = (lo + hi) // 2
                if val(buf, mid) <= threshold:
                    lo = mid + 1
                else:
                    hi = mid
            h.update(buf[8 * pos:8 * lo])
            count += lo - pos
            print(f"sha256 10^{exp}: {h.hexdigest()}")
            threshold *= 10
            exp += 1
            pos = lo
    print(f"count: {count}")
    print(f"sha256 final: {h.hexdigest()}")


if __name__ == "__main__":
    main()
