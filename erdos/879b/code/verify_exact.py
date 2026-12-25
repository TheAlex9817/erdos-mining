import math
import os
import subprocess
import tempfile
import time
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_FAST = None
_TMP = None


def is_prime(x):
    if x < 2:
        return False
    i = 2
    while i * i <= x:
        if x % i == 0:
            return False
        i += 1
    return True


def primes_le(n):
    return [i for i in range(2, n + 1) if is_prime(i)]


def a186736_exact(n):
    primes = primes_le(n)
    current = [0] * len(primes)
    best = [0, []]

    def recurse(i, length, s):
        if i < 0:
            if s > best[0]:
                best[0] = s
                best[1] = current[:length].copy()
            return
        if s + n * (i + 1) < best[0]:
            return
        p = primes[i]
        powered = p
        while powered <= n:
            current[length] = powered
            recurse(i - 1, length + 1, s + powered)
            for idx in range(length):
                cur = current[idx]
                if cur * powered <= n:
                    current[idx] = cur * powered
                    recurse(i - 1, length, s - cur + cur * powered)
                    current[idx] = cur
            powered *= p

    recurse(len(primes) - 1, 0, 0)
    st = best[1]
    if n >= 1:
        st = [1] + st
    return best[0] + 1, st


def fast(n):
    global _FAST, _TMP
    if _FAST is None:
        _TMP = tempfile.TemporaryDirectory(prefix="a186736_verify_")
        _FAST = os.path.join(_TMP.name, "a186736_fast")
        subprocess.check_call(
            [
                "g++",
                "-O2",
                "-std=c++17",
                os.path.join(HERE, "a186736_fast.cpp"),
                "-o",
                _FAST,
            ]
        )
    out = subprocess.check_output([_FAST, str(n)]).decode().strip()
    return int(out)


def main():
    examples = {
        30: [1, 11, 13, 17, 19, 23, 25, 27, 28, 29],
        51: [1, 13, 19, 23, 25, 29, 31, 37, 41, 43, 44, 47, 49, 51],
    }
    errors = 0
    for n, S in examples.items():
        ok = all(math.gcd(a, b) == 1 for i, a in enumerate(S) for b in S[i + 1 :])
        print(f"example n={n}: pairwise_coprime={ok} sum={sum(S)}")
        if not ok or sum(S) != (193 if n == 30 else 453):
            errors += 1

    samples = [1, 2, 5, 10, 30, 51, 100]
    for n in samples:
        t = time.time()
        val, S = a186736_exact(n)
        dt = time.time() - t
        ok = (n == 1 and S == [1]) or (
            all(math.gcd(a, b) == 1 for i, a in enumerate(S) for b in S[i + 1 :])
            and max(S) <= n
            and sum(S) == val
        )
        print(
            f"python_exact n={n}: G={val} set_size={len(S)} pairwise={ok} "
            f"max={max(S) if S else None} time={dt:.4f}s"
        )
        if not ok:
            errors += 1

    extra = [100, 200, 500]
    print("\nCross-check Python exact vs fast C++:")
    for n in extra:
        t = time.time()
        val, _ = a186736_exact(n)
        dt = time.time() - t
        fv = fast(n)
        print(
            f"n={n}: python={val} fast={fv} match={val == fv} "
            f"python_time={dt:.4f}s"
        )
        if val != fv:
            errors += 1

    if errors:
        print("VERIFICATION_FAILED", errors)
        sys.exit(1)
    print("ALL_EXACT_CHECKS_PASSED")


if __name__ == "__main__":
    main()
