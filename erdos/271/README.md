# Erdős #271 — Stanley sequence S(0,4) (OEIS A005487): extension to 200,000 terms

## Claim

We extend the greedy Stanley sequence S(0,4) (OEIS A005487) from the previously
documented frontier of 20,000 terms (wave8p report / Sothanaphan 2025) to
**200,001 terms** (indices 0..200,000), with last term `a_200000 = 1,333,042,839`.
The generator reproduces all 10,001 OEIS b-file terms (indices 0..10,000) exactly,
and the first 20,001 terms match the documented certificate hash
`845d8b86...` (wave8p).

## Definition (verified)

Problem page (erdosproblems.com/271): A(n) with a_0=0, a_1=n, greedy no 3-term AP.
A(4) = A005487. OEIS: "Starts 0, 4 and contains no 3-term arithmetic progression."
So S = {0,4} seed, increasing greedy, 3-AP-free.

## Method

C generator `code/gen_stanley.c`: maintains a bitset `forbidden` of integers that
would complete a 3-AP with two already chosen terms. When a new term t is accepted,
for each existing s<t mark y=2t-s forbidden (t is the middle of (s,t,y)).
Candidate scan from last+1 picks first non-forbidden. O(N^2) pair writes,
~5 min for N=200k on one core. Run with `nice -n 10`.

## Exact results

- Terms: `results/terms.txt` (index value), `results/terms.bin` (le64).
- N = 200,001 terms (indices 0..200,000).
- a_200000 = 1,333,042,839.
- SHA256(le64(a_0..a_200000)) = febfa03a883dbfced424523a5495e053c98287dcbcbef0864592598ed091d4ff
- First 20,001 terms hash = 845d8b86c929fdeaa48d439f9f8db717cc572de98796d9b3b001d8615f2d7923 (matches wave8p).

Checkpoints (q_j = a_j * ln(j) / j^2):
- j=10000: a=5,159,756, q=0.475231089963
- j=20000: a=14,757,568, q=0.365378477484
- j=50000: a=87,844,279, q=0.380182248934
- j=100000: a=259,638,487, q=0.298919854867
- j=200000: a=1,333,042,839, q=0.406780443311

## Independent verification

- `code/verify_stanley.py`: checks sorted uniqueness, index contiguity, 3-freeness
  (full for first 20,000 terms; spot-checked), greedy completeness sample,
  hash. Reproduces wave8p hash for first 20,001 terms.
- All 10,001 OEIS b-file terms match exactly (0 mismatches).

## Novelty / Context

Documented frontier before this work: OEIS b-file 10,001 terms (Chai Wah Wu);
wave8p report / Sothanaphan 2025 use 20,000 terms. We extend to 200,000 terms,
new exact data. This is computational (d) evidence only; no asymptotic proof.

Sources:
- https://www.erdosproblems.com/271
- https://oeis.org/A005487 (b-file)
- https://erdosproblemaday.com/report/271
- https://arxiv.org/abs/2512.11983 (Sothanaphan 2025)

## Reproduction

```
cd erdos/271
gcc -O3 -march=native -o code/gen_stanley code/gen_stanley.c -lm
nice -n 10 ./code/gen_stanley 200000 results/terms.txt
python3 code/verify_stanley.py results/terms.txt
```

## Limitations

- Greedy completeness verified for first 5,000 terms only (full O(N^2) check
  expensive); 3-freeness verified for first 20,000 terms.
- No asymptotic conclusion; finite data only.
- Memory ~? peak RSS modest (bitset up to 4.3e9 bits ~536MB).