#!/usr/bin/env python3
"""Independent verifier for Erdős #689 finite search.

Re-checks:
  (A) Counting bound: for n <= 136, sum_{p prime, p<=n} ceil(n/p) < 2n,
      so no assignment can give every integer >=2 hits.
  (B) Sound backtracking solver returns NO SOLUTION for representative n
      in {137, 200, 380, 400} (within time budget).
  (C) Presence of required package files.
"""
import os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CODE = os.path.join(ROOT, "code")
LOGS = os.path.join(ROOT, "logs")

def isprime(n):
    if n < 2: return False
    if n < 4: return True
    if n % 2 == 0: return False
    i = 3
    while i*i <= n:
        if n % i == 0: return False
        i += 2
    return True

def primes_upto(n):
    return [p for p in range(2, n+1) if isprime(p)]

def counting_bound_ok():
    # returns True if for all n in 1..136, maxhits < 2n
    for n in range(1, 137):
        ps = primes_upto(n)
        maxhits = sum((n + p - 1)//p for p in ps)
        if maxhits >= 2*n:
            print(f"COUNTING BOUND FAILS at n={n}: maxhits={maxhits} >= {2*n}")
            return False
    print("Counting bound OK: for all n in 1..136, maxhits < 2n")
    return True

def run_solver(n, timeout=300):
    r = subprocess.run(
        ["python3", os.path.join(CODE, "solve.py"), str(n), str(timeout-10)],
        capture_output=True, text=True, timeout=timeout,
        cwd=ROOT,
    )
    out = r.stdout + r.stderr
    return "NO SOLUTION" in out, out

def solver_checks():
    ok = True
    for n in [137, 200, 380, 400]:
        print(f"Running solver for n={n}...")
        passed, out = run_solver(n, timeout=400)
        if passed:
            print(f"  n={n}: NO SOLUTION (verified)")
        else:
            print(f"  n={n}: NOT verified as NO SOLUTION")
            print(out[:500])
            ok = False
    return ok

def file_checks():
    required = [
        "README.md", "body.txt",
        "code/solve.py", "code/verify.py",
        "logs/source_erdosproblems_689.html",
        "logs/source_erdosproblemaday_689.html",
        "logs/source_mathmining_home.html",
        "logs/mathmining_689_extract.txt",
    ]
    ok = True
    for f in required:
        p = os.path.join(ROOT, f)
        if not os.path.exists(p):
            print(f"MISSING: {f}")
            ok = False
    if ok:
        print("All required files present")
    return ok

def main():
    results = []
    results.append(("counting_bound", counting_bound_ok()))
    results.append(("solver_checks", solver_checks()))
    results.append(("file_checks", file_checks()))
    print("\n=== VERIFICATION SUMMARY ===")
    for name, ok in results:
        print(f"  {name}: {'PASS' if ok else 'FAIL'}")
    if all(ok for _, ok in results):
        print("OVERALL: PASS")
        sys.exit(0)
    else:
        print("OVERALL: FAIL")
        sys.exit(1)

if __name__ == "__main__":
    main()
