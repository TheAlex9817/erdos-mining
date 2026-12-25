#!/usr/bin/env python3
"""Reconstruct explicit additive 2-bases from the tables in Kohonen (2014),
arXiv:1403.5945, Tables 1-3, and verify each one directly.

Conventions:
- Kohonen's "length k" counts nonzero elements; the full basis including 0
  has m = k+1 elements.  Our R(m) is Kohonen's n2(k) (or n*2(k) restricted).
- Table 2 gives extremal restricted bases for k=1..24.  For k=1..9 and
  11..24 these are also unrestricted-extremal (n2(k) = n*2(k)); for k=10
  the unrestricted-extremal basis (range 46) is in Table 1 and is included
  below.  For k=25..41 Table 3 gives extremal restricted bases; these prove
  lower bounds R(k+1) >= n*2(k); unrestricted extremality is not claimed.

Writes:
  results/bases_by_m.json
  results/r_bounds_table.tsv
  results/exact_g_table.tsv          (n = 0..228)
  results/bounds_table.tsv           (interval bounds n = 0..562)
  results/new_exact_witnesses.json   (n = 213..228)
"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RES = os.path.join(ROOT, "results")

table2 = """
1 2 S 0 1
2 4 S 0 1 2
3 8 S 0 1 3 4
4 12 S 0 1 3 5 6
5 16 S 0 1 3 5 7 8
6 20 S 0 1 2 5 8 9 10
6 20 S 0 1 3 5 7 9 10
7 26 S 0 1 2 5 8 11 12 13
7 26 S 0 1 3 4 9 10 12 13
8 32 S 0 1 2 5 8 11 14 15 16
9 40 S 0 1 3 4 9 11 16 17 19 20
11 54 S 0 1 3 4 9 11 16 18 23 24 26 27
11 54 S 0 1 3 5 6 13 14 21 22 24 26 27
12 64 S 0 1 3 4 9 11 16 21 23 28 29 31 32
13 72 S 0 1 3 4 9 11 16 20 25 27 32 33 35 36
14 80 S 0 1 3 4 5 8 ... +6 ... 32 35 36 37 39 40
15 92 S 0 1 3 4 5 8 ... +6 ... 38 41 42 43 45 46
16 104 S 0 1 3 4 5 8 ... +6 ... 44 47 48 49 51 52
17 116 S 0 1 3 4 5 8 ... +6 ... 50 53 54 55 57 58
18 128 S 0 1 3 4 5 8 ... +6 ... 56 59 60 61 63 64
19 140 S 0 1 3 4 5 8 ... +6 ... 62 65 66 67 69 70
20 152 S 0 1 3 4 5 8 ... +6 ... 68 71 72 73 75 76
21 164 S 0 1 3 4 5 8 ... +6 ... 74 77 78 79 81 82
21 164 S 0 1 3 4 6 10 13 15 21 ... +8 ... 61 67 69 72 76 78 79 81 82
22 180 S 0 1 3 4 6 10 13 15 21 ... +8 ... 69 75 77 80 84 86 87 89 90
23 196 S 0 1 3 4 6 10 13 15 21 ... +8 ... 77 83 85 88 92 94 95 97 98
24 212 S 0 1 3 4 6 10 13 15 21 ... +8 ... 85 91 93 96 100 102 103 105 106
"""
table3 = """
25 228 S 0 1 3 4 6 10 13 15 21 ... +8 ... 93 99 101 104 108 110 111 113 114
26 244 S 0 1 3 4 6 10 13 15 21 ... +8 ... 101 107 109 112 116 118 119 121 122
27 262 S 0 1 3 4 5 8 11 15 16 ... +9 ... 115 116 120 123 126 127 128 130 131
28 280 S 0 1 3 4 5 8 11 15 16 ... +9 ... 124 125 129 132 135 136 137 139 140
29 298 S 0 1 3 4 5 8 11 15 16 ... +9 ... 133 134 138 141 144 145 146 148 149
30 316 S 0 1 3 4 5 8 11 15 16 25 34 ... +9 ... 124 133 142 143 147 150 153 154 155 157 158
31 338 S 0 1 3 4 7 8 9 16 17 21 24 ... +11 ... 145 148 152 153 160 161 162 165 166 168 169
32 360 S 0 1 3 4 7 8 9 16 17 21 24 ... +11 ... 156 159 163 164 171 172 173 176 177 179 180
33 382 S 0 1 3 4 7 8 9 16 17 21 24 ... +11 ... 167 170 174 175 182 183 184 187 188 190 191
34 404 S 0 1 3 4 7 8 9 16 17 21 24 ... +11 ... 178 181 185 186 193 194 195 198 199 201 202
35 426 S 0 1 3 4 7 8 9 16 17 21 24 ... +11 ... 189 192 196 197 204 205 206 209 210 212 213
36 448 S 0 1 3 4 7 8 9 16 17 21 24 ... +11 ... 200 203 207 208 215 216 217 220 221 223 224
37 470 S 0 1 3 4 7 8 9 16 17 21 24 ... +11 ... 211 214 218 219 226 227 228 231 232 234 235
38 492 S 0 1 3 4 7 8 9 16 17 21 24 ... +11 ... 222 225 229 230 237 238 239 242 243 245 246
39 514 S 0 1 3 4 7 8 9 16 17 21 24 ... +11 ... 233 236 240 241 248 249 250 253 254 256 257
40 536 S 0 1 3 4 7 8 9 16 17 21 24 35 46 ... +11 ... 222 233 244 247 251 252 259 260 261 264 265 267 268
41 562 S 0 1 2 5 7 10 11 19 21 22 25 29 30 ... +13 ... 251 252 256 259 260 262 270 271 274 276 279 280 281
"""

A001212 = [None, 2, 4, 8, 12, 16, 20, 26, 32, 40, 46, 54, 64, 72, 80, 92,
           104, 116, 128, 140, 152, 164, 180, 196, 212]
# A001212[i] (i=1..24) is R(i+1), the maximum range of an (i+1)-element basis
# including 0, i.e. i nonzero denominations; R(1)=0.

def parse_line(line):
    toks = line.split()
    k, rng, flag = int(toks[0]), int(toks[1]), toks[2]
    rest = toks[3:]
    if "..." not in rest:
        return k, rng, flag, [int(x) for x in rest]
    i1 = rest.index("...")
    i2 = rest.index("...", i1 + 1)
    before = [int(x) for x in rest[:i1]]
    c = int(rest[i1 + 1][1:])
    after = [int(x) for x in rest[i2 + 1:]]
    fill = list(range(before[-1] + c, after[0], c))
    return k, rng, flag, before + fill + after

def coverage_prefix(A):
    S = set()
    for i, a in enumerate(A):
        for b in A[i:]:
            S.add(a + b)
    p = 0
    while p in S:
        p += 1
    return p - 1

def main():
    bases = {}
    for line in (table2.strip() + "\n" + table3.strip()).splitlines():
        k, rng, flag, basis = parse_line(line)
        assert len(basis) == k + 1, (k, len(basis))
        assert all(basis[i] < basis[i+1] for i in range(len(basis)-1))
        assert basis[0] == 0
        assert coverage_prefix(basis) >= rng, (k, rng, coverage_prefix(basis))
        if k in bases:
            continue  # keep first listed (all have same range)
        bases[k] = {"k_nonzero": k, "m_elements": k + 1, "range": rng,
                    "kind": "exact_extremal" if k <= 24 else "restricted_lower_bound",
                    "basis": basis}
    # k=10: unrestricted extremal basis from Table 1 (range 46)
    b10 = [0, 1, 2, 3, 7, 11, 15, 19, 21, 22, 24]
    assert len(b10) == 11 and coverage_prefix(b10) == 46
    bases[10] = {"k_nonzero": 10, "m_elements": 11, "range": 46,
                 "kind": "exact_extremal_nonrestricted",
                 "basis": b10, "source": "Kohonen (2014) Table 1"}
    os.makedirs(RES, exist_ok=True)
    out = {}
    for k in sorted(bases):
        d = bases[k]
        out[str(d["m_elements"])] = d
    with open(os.path.join(RES, "bases_by_m.json"), "w") as f:
        json.dump(out, f, indent=1, sort_keys=True)

    # write r_bounds_table.tsv
    lines = ["m\tk_nonzero\tbasis_size\trange_lower_or_exact\tkind\tsource"]
    for m in sorted(int(x) for x in out):
        d = out[str(m)]
        src = d.get("source", "Kohonen (2014) Table 2" if m <= 25 else "Kohonen (2014) Table 3")
        lines.append(f"{m}\t{d['k_nonzero']}\t{len(d['basis'])}\t{d['range']}\t{d['kind']}\t{src}")
    with open(os.path.join(RES, "r_bounds_table.tsv"), "w") as f:
        f.write("\n".join(lines) + "\n")

    # Exact R(m) for m=1..25 from A001212 (plus R(1)=0)
    R_exact = {1: 0}
    for k in range(1, 25):
        R_exact[k + 1] = A001212[k]
    # R(26) lower bound from k=25 restricted basis (range 228)
    R_lb = dict(R_exact)
    for m in range(1, 43):
        if str(m) in out and out[str(m)]["range"] > R_lb.get(m, -1):
            R_lb[m] = out[str(m)]["range"]
    # Exact g(n) for n=0..212 from R_exact, and 213..228 from R_lb(26)=228 & R_exact(25)=212
    exact_rows = ["n\tg\tstatus\tbasis_size\tevidence"]
    exact_rows.append("0\t1\texact_published_derived\t1\tA={0}")
    for n in range(1, 213):
        m = min(m for m, r in R_exact.items() if r >= n)
        exact_rows.append(f"{n}\t{m}\texact_published_derived\t{m}\tA001212(k) / Kohonen Table 2")
    # witness for n=213..228: k=25 basis, m=26
    w = out["26"]
    assert w["range"] == 228 and len(w["basis"]) == 26
    for n in range(213, 229):
        assert all(a <= n for a in w["basis"]) and coverage_prefix(w["basis"]) >= n
        exact_rows.append(f"{n}\t26\texact_new_conditional\t26\tKohonen (2014) Table 3 k=25 basis, R(25)=212")
    with open(os.path.join(RES, "exact_g_table.tsv"), "w") as f:
        f.write("\n".join(exact_rows) + "\n")

    # new_exact_witnesses.json for n=213..228
    newwit = {}
    for n in range(213, 229):
        A = [a for a in w["basis"] if a <= n]
        newwit[str(n)] = {"g": 26, "basis": A, "coverage_prefix": coverage_prefix(A),
                          "conditional_on": "published R(25)=212 (OEIS A001212 a(24)=212)"}
    with open(os.path.join(RES, "new_exact_witnesses.json"), "w") as f:
        json.dump(newwit, f, indent=1)

    # interval bounds table n=0..562
    bounds = ["n_min\tn_max\tlower_g\tupper_g\tstatus\twitness_m"]
    # exact part
    prev = None
    start = 0
    cur_g = 1
    # combine exact n=0..228
    rows = []
    for n in range(0, 229):
        if n == 0:
            g = 1
        elif n <= 212:
            g = min(m for m, r in R_exact.items() if r >= n)
        else:
            g = 26
        rows.append((n, g, g, "exact" if n <= 212 else "exact_new_conditional"))
    # 229..562: lower=26, upper = min m in R_lb with range>=n
    for n in range(229, 563):
        ms = [m for m, r in R_lb.items() if r >= n]
        upper = min(ms)
        rows.append((n, 26, upper, "bound"))
    # compress consecutive rows with same (lo,hi,status)
    i = 0
    while i < len(rows):
        j = i
        key = rows[i][1:]
        while j + 1 < len(rows) and rows[j + 1][1:] == key and rows[j+1][0] == rows[j][0] + 1:
            j += 1
        n0, lo, hi, st = rows[i][0], rows[i][1], rows[i][2], rows[i][3]
        wm = ""
        if st.startswith("exact"):
            wm = str(lo)
        elif hi:
            wm = str(hi)
        bounds.append(f"{n0}\t{rows[j][0]}\t{lo}\t{hi}\t{st}\t{wm}")
        i = j + 1
    with open(os.path.join(RES, "bounds_table.tsv"), "w") as f:
        f.write("\n".join(bounds) + "\n")
    print("wrote results/bases_by_m.json, r_bounds_table.tsv, exact_g_table.tsv, bounds_table.tsv, new_exact_witnesses.json")
    print(f"exact g table: n=0..228; new exact range n=213..228 with 26-element witness (prefix {coverage_prefix(w['basis'])})")

if __name__ == "__main__":
    main()
