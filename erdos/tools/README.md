# SAT/UNSAT toolchain with certificates

Vendored and locally compiled SAT solver + proof checkers for Erdős-problem
mining. Everything is built inside `erdos/tools/`; nothing is installed on the
system and nothing is written outside `erdos/`.

## Layout

| path | contents |
|---|---|
| `bin/` | compiled binaries |
| `vendor/` | extracted upstream sources (tarballs, no `.git` directories) |
| `downloads/` | upstream tarballs used for the build |
| `tests/` | test CNFs and `gen_cnf.py` generator |
| `logs/` | real build/solver/checker logs from the last runs |
| `work/` | scratch DRAT/LRAT proofs produced by tests (regenerable) |
| `sat.sh` | wrapper around the toolchain |
| `test_tools.sh` | reproducible functional test |

## Versions / provenance

Downloaded and built on 2026-12-22.

| tool | version | upstream commit | tarball SHA256 |
|---|---|---|---|
| CaDiCaL | rel-3.1.1 (`VERSION` = 3.1.1) | `601d873c26b9061c6f35a5a39d59a18ed175010e` | `dad0837f6b49d6ede0f4f50fa91df4dee3b7a217ba069a23f16304916f99cdee` |
| drat-trim | v05.22.2023 | `2e5e29cb0019d5cfd547d4208dca1b3ec290349f` | `9ca38a8a95ac047bb71f232f8ef1a30a6eaf157b2b87a098719018eff17c99a6` |
| cake_lpr / cake_lsr | master snapshot | `2f20b1486c7c22d9e78417c6e956004b3f0bf1f2` (API head at download time) | `2e36e2af1c707db5183b25d5e97d74f2db827ab1c73ba6efb92953e246560184` |

Project pages and tarball URLs:

- CaDiCaL – https://github.com/arminbiere/cadical
  - https://codeload.github.com/arminbiere/cadical/tar.gz/refs/tags/rel-3.1.1
- drat-trim – https://github.com/marijnheule/drat-trim
  - https://codeload.github.com/marijnheule/drat-trim/tar.gz/refs/tags/v05.22.2023
- cake_lpr – https://github.com/tanyongkiam/cake_lpr
  - https://codeload.github.com/tanyongkiam/cake_lpr/tar.gz/refs/heads/master

Build environment: gcc/g++ 16.2.1, GNU Make 4.4.1, curl 8.23.0, Linux x86_64.

## Build

All binaries land in `bin/`; all sources stay under `vendor/`.

### CaDiCaL (MIT)

```
cd vendor/cadical-rel-3.1.1
./configure
make -j8
cp build/cadical ../../bin/
```

`configure` generates a proxy `makefile` and builds in `build/`. There is no
`install` target; the binary is copied by hand.

### drat-trim (MIT-style, Heule & Wetzler)

The upstream Makefile compiles with `-std=c99` only. With GCC 16 and a recent
glibc, `getc_unlocked` is then not declared and the build fails
(`error: implicit declaration of function 'getc_unlocked'`), so `-D_GNU_SOURCE`
is added. The upstream sources are unmodified.

```
cd vendor/drat-trim-05.22.2023
gcc drat-trim.c   -std=c99 -D_GNU_SOURCE -O2            -o drat-trim
gcc lrat-check.c  -std=c99 -D_GNU_SOURCE -DLONGTYPE -O2 -o lrat-check
gcc compress.c    -std=c99 -D_GNU_SOURCE -DLONGTYPE -O2 -o compress
gcc decompress.c  -std=c99 -D_GNU_SOURCE -DLONGTYPE -O2 -o decompress
gcc gapless.c     -std=c99 -D_GNU_SOURCE -O2            -o gapless
cp drat-trim lrat-check compress decompress gapless ../../bin/
```

### cake_lpr / cake_lsr (CakeML, BSD-3-Clause)

The repository ships CakeML-generated assembly (`cake_lpr.S`, `cake_lsr.S`,
`basis_ffi.c`); no CakeML toolchain is needed, only a C compiler.

```
cd vendor/cake_lpr-master
make cake_lpr cake_lsr
cp cake_lpr cake_lsr ../../bin/
```

which runs `cc -O2 basis_ffi.c cake_lpr.S -o cake_lpr` and
`cc -O2 basis_ffi.c cake_lsr.S -o cake_lsr`.

## Usage

```
./sat.sh solve   tests/php_5_4.cnf work/php.drat    # CaDiCaL, exit 20 = UNSAT
./sat.sh drat    tests/php_5_4.cnf work/php.drat    # drat-trim  -> s VERIFIED
./sat.sh lrat    tests/php_5_4.cnf work/php.drat work/php.lrat
./sat.sh lpr     tests/php_5_4.cnf work/php.lrat    # cake_lpr   -> s VERIFIED UNSAT
./sat.sh certify tests/php_5_4.cnf                  # all of the above
```

Certificate chain:

1. `cadical --no-binary <cnf> <proof.drat>` – exit 10 (SAT) or 20 (UNSAT).
   ASCII DRAT is requested explicitly because CaDiCaL writes binary DRAT by
   default.
2. `drat-trim <cnf> <proof.drat>` – independent DRAT check (`s VERIFIED`).
3. `drat-trim <cnf> <proof.drat> -L <proof.lrat>` – elaborate the DRAT proof
   into LRAT with clause IDs and hints.
4. `cake_lpr <cnf> <proof.lrat>` – verified CakeML LPR checker
   (`s VERIFIED UNSAT`; LPR is a superset of LRAT).

## Verification

`./test_tools.sh` (17 checks, all passing on 2026-12-22):

- binaries present: `cadical`, `drat-trim`, `cake_lpr`
- `tests/unsat_small.cnf` (2 vars): UNSAT -> DRAT verified -> LRAT -> cake_lpr verified
- `tests/sat_small.cnf` (2 vars): SAT exit code 10
- `tests/php_5_4.cnf` (20 vars, 45 clauses, pigeonhole): full UNSAT chain
- `tests/k4_3col.cnf` (12 vars, 34 clauses, K4 with 3 colors): full UNSAT chain
- negative control: a truncated PHP proof is rejected by drat-trim

The PHP and K4 instances are regenerated from `tests/gen_cnf.py` on every run.
Per-case logs are in `logs/`.

Caveat worth knowing: a formula that is UNSAT by plain unit propagation
(e.g. `tests/unsat_small.cnf`) is "verified" by drat-trim even with a mutilated
proof, because the conflict follows from the formula alone. The negative
control therefore uses PHP(5,4).

`cake_lsr` is built as well but only accepts binary LSR proofs; no LSR proof
producer (e.g. `dsr-trim`) is vendored, so it is not exercised by default.

## Binaries

| binary | size |
|---|---|
| `bin/cadical` | 2.2M |
| `bin/cake_lpr` | 640K |
| `bin/cake_lsr` | 348K |
| `bin/drat-trim` | 52K |
| `bin/lrat-check` | 24K |
| `bin/compress`, `bin/decompress`, `bin/gapless` | 16K each |

## Licenses

- CaDiCaL: MIT (`vendor/cadical-rel-3.1.1/LICENSE`)
- drat-trim: MIT-style (`vendor/drat-trim-05.22.2023/LICENSE`)
- cake_lpr / cake_lsr: CakeML copyright notice, BSD 3-Clause
  (`vendor/cake_lpr-master/LICENSE`)

## Pending / not done

- nauty/traces (optional graph canonicalization) was not vendored.
- cake_lpr is used as shipped (pre-generated CakeML assembly); it was not
  rebuilt from CakeML sources.
- No system packages were installed; everything is local to this directory.
