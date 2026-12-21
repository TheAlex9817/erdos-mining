# LOG: exact runs for Erdős #132, n = 7

All commands were run in `/home/alexis/Documentos/git/General/erdos/132/n7`
with Python 3.15.2 (standard library only: `fractions`, `itertools`, `math`).

## Environment

```
$ python3 --version
Python 3.15.2
```

## Self-tests

```
$ python3 test_exact.py
ALL OK
$ python3 test_enumeration.py
ALL OK
$ python3 test_orbits.py
ALL OK
$ python3 test_canonical.py
test_canonical: ALL OK
$ python3 test_fm.py
FM test done: 500 systems, 185 exact-feasible, unsound cases: 0
$ python3 test_gram.py
OK   square: feasible ...
OK   pentagon: feasible ...
OK   triangle+centre: feasible ...
OK   hexagon+centre: feasible [('feasible', (Fraction(3, 1), Fraction(4, 1)))]
ALL OK
```

(`test_fm.py` compares the exact Fourier-Motzkin cone decision with rational
sampling on random systems; `test_gram.py` checks the Gram decision on known
realisable sets.)

## Verification driver

Exact command (all 20 profiles a 7-point counterexample could have):

```
python3 run_profile.py 21 20,1 19,2 18,3 17,4 16,5 15,6 14,7 8,13 9,12 10,11 \
    10,10,1 12,8,1 11,9,1 11,8,2 10,9,2 10,8,3 9,9,3 9,8,4 8,8,5
```

Key output (`final_run.log`): per profile, number of K7 isomorphism classes
that survive every prune, their verdicts (infeasible / feasible / unknown),
orbit nodes visited, nodes per level, wall time.

```
profile=(21,)              orbits=     0 infeasible=     0 feasible=  0 unknown=  0 nodes=       5 levels=[1, 1, 1, 1, 1, 0, 0, 0]  0.0s
profile=(20, 1)            orbits=     0 infeasible=     0 feasible=  0 unknown=  0 nodes=       7 levels=[1, 1, 2, 2, 1, 0, 0, 0]  0.0s
profile=(19, 2)            orbits=     0 infeasible=     0 feasible=  0 unknown=  0 nodes=      11 levels=[1, 1, 2, 3, 3, 1, 0, 0]  0.1s
profile=(18, 3)            orbits=     0 infeasible=     0 feasible=  0 unknown=  0 nodes=      15 levels=[1, 1, 2, 4, 5, 2, 0, 0]  0.2s
profile=(17, 4)            orbits=     1 infeasible=     1 feasible=  0 unknown=  0 nodes=      19 levels=[1, 1, 2, 4, 6, 3, 1, 1]  0.4s
profile=(16, 5)            orbits=     3 infeasible=     3 feasible=  0 unknown=  0 nodes=      22 levels=[1, 1, 2, 4, 6, 4, 1, 3]  0.5s
profile=(15, 6)            orbits=     6 infeasible=     6 feasible=  0 unknown=  0 nodes=      27 levels=[1, 1, 2, 4, 6, 5, 2, 6]  0.6s
profile=(14, 7)            orbits=     7 infeasible=     7 feasible=  0 unknown=  0 nodes=      28 levels=[1, 1, 2, 4, 6, 5, 2, 7]  0.7s
profile=(8, 13)            orbits=     2 infeasible=     2 feasible=  0 unknown=  0 nodes=      22 levels=[1, 1, 2, 4, 6, 5, 1, 2]  0.6s
profile=(9, 12)            orbits=     3 infeasible=     3 feasible=  0 unknown=  0 nodes=      24 levels=[1, 1, 2, 4, 6, 5, 2, 3]  0.7s
profile=(10, 11)           orbits=     3 infeasible=     3 feasible=  0 unknown=  0 nodes=      24 levels=[1, 1, 2, 4, 6, 5, 2, 3]  0.7s
profile=(10, 10, 1)        orbits=    18 infeasible=    18 feasible=  0 unknown=  0 nodes=      83 levels=[1, 1, 3, 7, 25, 20, 8, 18]  10.7s
profile=(12, 8, 1)         orbits=    44 infeasible=    44 feasible=  0 unknown=  0 nodes=     110 levels=[1, 1, 3, 7, 25, 20, 9, 44]  10.8s
profile=(11, 9, 1)         orbits=    30 infeasible=    30 feasible=  0 unknown=  0 nodes=      96 levels=[1, 1, 3, 7, 25, 20, 9, 30]  10.9s
profile=(11, 8, 2)         orbits=   111 infeasible=   111 feasible=  0 unknown=  0 nodes=     235 levels=[1, 1, 3, 9, 43, 49, 18, 111]  37.9s
profile=(10, 9, 2)         orbits=    69 infeasible=    69 feasible=  0 unknown=  0 nodes=     189 levels=[1, 1, 3, 9, 43, 49, 14, 69]  38.2s
profile=(10, 8, 3)         orbits=   170 infeasible=   170 feasible=  0 unknown=  0 nodes=     340 levels=[1, 1, 3, 10, 57, 72, 26, 170]  80.1s
profile=(9, 9, 3)          orbits=   147 infeasible=   147 feasible=  0 unknown=  0 nodes=     317 levels=[1, 1, 3, 10, 57, 72, 26, 147]  81.6s
profile=(9, 8, 4)          orbits=   297 infeasible=   297 feasible=  0 unknown=  0 nodes=     507 levels=[1, 1, 3, 10, 63, 88, 44, 297]  124.0s
profile=(8, 8, 5)          orbits=   545 infeasible=   545 feasible=  0 unknown=  0 nodes=     771 levels=[1, 1, 3, 10, 65, 103, 43, 545]  167.7s
```
