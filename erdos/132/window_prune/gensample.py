import random
nc = 5
items = [(i, j, s) for i in range(nc) for j in range(nc) for s in (1, -1)]
rng = random.Random(132)
with open("rand5000.txt", "w") as f:
    for _ in range(5000):
        case = rng.sample(items, 10)
        f.write(" ".join("%d %d %d" % (i, j, s) for (i, j, s) in case) + "\n")
print("wrote rand5000.txt")
