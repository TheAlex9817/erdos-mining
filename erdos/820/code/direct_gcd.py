#!/usr/bin/env python3
"""Straight exact GMP census without the small-prime sieve.

For every n in [start, end], compute gcd(2^n - 1, 3^n - 1) with GMP and
write n when the gcd is 1. Used as an independent recomputation of the
main census over the whole range 1..200000.
"""
import argparse
import ctypes
import ctypes.util
import time


class MPZ(ctypes.Structure):
    _fields_ = [
        ("_mp_alloc", ctypes.c_int),
        ("_mp_size", ctypes.c_int),
        ("_mp_d", ctypes.c_void_p),
    ]


def load_gmp():
    lib = ctypes.CDLL(ctypes.util.find_library("gmp") or "libgmp.so.10")
    lib.__gmpz_init.argtypes = [ctypes.c_void_p]
    lib.__gmpz_clear.argtypes = [ctypes.c_void_p]
    lib.__gmpz_ui_pow_ui.argtypes = [ctypes.c_void_p, ctypes.c_ulong, ctypes.c_ulong]
    lib.__gmpz_sub_ui.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_ulong]
    lib.__gmpz_gcd.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p]
    lib.__gmpz_cmp_ui.argtypes = [ctypes.c_void_p, ctypes.c_ulong]
    lib.__gmpz_cmp_ui.restype = ctypes.c_int
    return lib


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--start", type=int, default=1)
    ap.add_argument("--end", type=int, required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    lib = load_gmp()
    a, b, g = MPZ(), MPZ(), MPZ()
    lib.__gmpz_init(ctypes.byref(a))
    lib.__gmpz_init(ctypes.byref(b))
    lib.__gmpz_init(ctypes.byref(g))
    t0 = time.time()
    good = []
    total = args.end - args.start + 1
    for idx, n in enumerate(range(args.start, args.end + 1), 1):
        lib.__gmpz_ui_pow_ui(ctypes.byref(a), 2, n)
        lib.__gmpz_sub_ui(ctypes.byref(a), ctypes.byref(a), 1)
        lib.__gmpz_ui_pow_ui(ctypes.byref(b), 3, n)
        lib.__gmpz_sub_ui(ctypes.byref(b), ctypes.byref(b), 1)
        lib.__gmpz_gcd(ctypes.byref(g), ctypes.byref(a), ctypes.byref(b))
        if lib.__gmpz_cmp_ui(ctypes.byref(g), 1) == 0:
            good.append(n)
        if idx % 10000 == 0:
            print(
                f"direct [{args.start},{args.end}] {idx}/{total} "
                f"good={len(good)} elapsed={round(time.time() - t0, 1)}s",
                flush=True,
            )
    lib.__gmpz_clear(ctypes.byref(a))
    lib.__gmpz_clear(ctypes.byref(b))
    lib.__gmpz_clear(ctypes.byref(g))
    with open(args.out, "w") as f:
        for n in good:
            f.write(f"{n}\n")
    print(
        f"direct [{args.start},{args.end}] DONE good={len(good)} "
        f"elapsed={round(time.time() - t0, 1)}s",
        flush=True,
    )


if __name__ == "__main__":
    main()
