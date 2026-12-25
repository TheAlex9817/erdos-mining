import sys

def run(k, X):
    s = set()
    maxc = 0
    while (maxc + 1) ** k <= X:
        maxc += 1
    pw = [i ** k for i in range(maxc + 1)]
    for a in range(maxc + 1):
        for b in range(a, maxc + 1):
            s2 = pw[a] + pw[b]
            if s2 > X:
                break
            if s2 + pw[b] > X:
                break
            for c in range(b, maxc + 1):
                val = s2 + pw[c]
                if val > X:
                    break
                s.add(val)
    # checkpoints
    cps = set()
    pp = 1
    while pp <= X:
        cps.add(pp); pp *= 10
    if 200000000 <= X: cps.add(200000000)
    if 500000000 <= X: cps.add(500000000)
    cps.add(X)
    for Xj in sorted(cps):
        print(f"k={k} X={Xj} count={sum(1 for v in s if v <= Xj)}")
    print(f"k={k} X={X} distinct={len(s)} triples_not_counted (set size)")

if __name__ == "__main__":
    k = int(sys.argv[1]); X = int(sys.argv[2])
    run(k, X)
