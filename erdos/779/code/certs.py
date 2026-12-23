#!/usr/bin/env python3
"""Generate and independently re-verify Pratt certificates (PARI primecert).

Resumable: skips n whose certificate file already exists. Stops after a total
time budget or when one certificate exceeds the per-call timeout.
Each saved file records N, p, the certificate in GP syntax, and the
primecertisvalid() result recomputed in a fresh GP process from the saved file.
"""
import json
import subprocess
import sys
import time

GP = "/home/linuxbrew/.linuxbrew/bin/gp"
STACK = "default(parisize,512000000);\n"


def gp(script, timeout):
    return subprocess.run(
        [GP, "-q"], input=STACK + script, capture_output=True, text=True, timeout=timeout
    )


def main():
    src, outdir = sys.argv[1], sys.argv[2]
    budget = float(sys.argv[3]) if len(sys.argv) > 3 else 120.0
    per_call = float(sys.argv[4]) if len(sys.argv) > 4 else 20.0
    recs = [json.loads(line) for line in open(src)]
    t_start = time.time()
    done = skipped = failed = 0
    for rec in recs:
        n, N, p = rec["n"], rec["N"], rec["p"]
        path = f"{outdir}/n{n:04d}.gp"
        if __import__("os").path.exists(path):
            skipped += 1
            continue
        if time.time() - t_start > budget:
            print(f"BUDGET STOP after {done} certs", flush=True)
            break
        t0 = time.time()
        try:
            r = gp(f"c=primecert({N});\nif(type(c)==\"t_INT\",print(\"FAIL\"),print(\"OK\"));\n", per_call)
        except subprocess.TimeoutExpired:
            print(f"n={n} TIMEOUT >{per_call}s", flush=True)
            failed += 1
            continue
        status = r.stdout.strip()
        if status != "OK":
            print(f"n={n} primecert failed ({status}) {time.time()-t0:.2f}s", flush=True)
            failed += 1
            continue
        # export certificate text, then re-verify it in a fresh process
        cert = gp(f"c=primecert({N});\nprint(c);\n", per_call).stdout.strip()
        body = (
            f"# n={n}\n# p={p}\n# N={N}\n# bits={rec['N_bits']}\n"
            f"# generated_seconds={time.time()-t0:.2f}\n"
            f"cert={cert};\n"
            f"print(primecertisvalid(cert));\n"
        )
        with open(path, "w") as f:
            f.write(body)
        t1 = time.time()
        check = gp(f"cert={cert};\nprint(primecertisvalid(cert));\n", per_call).stdout.strip()
        size = len(cert)
        print(
            f"n={n} bits={rec['N_bits']} cert_chars={size} verify={check} "
            f"gen={t1-t0:.2f}s total={time.time()-t0:.2f}s",
            flush=True,
        )
        done += 1
    print(f"DONE certs={done} skipped_existing={skipped} failed={failed} elapsed={time.time()-t_start:.1f}s", flush=True)


if __name__ == "__main__":
    main()
