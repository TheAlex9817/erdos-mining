# Erdős #1020 (conjetura de matching de Erdős): verificación exacta en casos pequeños

Fecha: 2026-12-22. Directorio: `erdos/1020/`. Fuente del enunciado:
`erdos/survey/pages/1020.txt` y `erdos/survey/statements.txt` (#1020).

Etiquetas: **[PROBADO]** (demostrado en la literatura), **[EXACTO]**
(computación exhaustiva verificable), **[CONDICIONAL]** (exacto solo módulo la
corrección de un solver o un lema citado), **[LITERATURA]**, **[ABIERTO]**.

## 1. Enunciado exacto y dominio

`f(n;r,k)` = máximo número de aristas de un hipergrafo `r`-uniforme en `n`
vértices sin `k` aristas disjuntas dos a dos (número de matching `<= k-1`).
Conjetura (Erdős): para `r >= 3`,

    f(n;r,k) = max( C(rk-1, r),  C(n,r) - C(n-k+1, r) ).

El enunciado Lean (`statements.txt`) impone `k >= 1` y `n >= r*k - 1`; el
enunciado de la página, sin rango, es falso para `n` pequeño. El brute force
total (`results_bruteforce.txt`) lo confirma: TODOS los casos con `n >= rk-1`
coinciden con la fórmula y TODOS los desacuerdos tienen `n < rk-1` (p. ej.
`r=3,k=2,n=4`: bruto 4, fórmula 10).

En el rango no trivial `n in [kr, (r+1)k]`: `n = kr` es Kleitman, `n < kr` es
trivial, y el segundo término domina para `n >= (r+1)k`.

## 2. Resultados

### 2.1 Filas cubiertas por la literatura

| caso | rango | etiqueta | referencia |
|---|---|---|---|
| r=2, todo k | todo n | [PROBADO] | Erdős–Gallai [ErGa59] |
| k=2, todo r | n >= 2r | [PROBADO] | Erdős–Ko–Rado |
| todo r, n=kr | n=kr | [PROBADO] | Kleitman [Kl68] |
| r=3, todo k | todo n | [PROBADO] | Łuczak–Mieczkowska [LuMi14] |
| n < kr | n < kr | [PROBADO] | trivial (f = C(n,r)) |

### 2.2 Verificación exacta por computación (esta sesión)

`emc_exact` enumera EXHAUSTIVAMENTE las familias shifted; es suficiente por el
lema de shifting (§3.4). Valores (salida en `results_exact.txt`):

| (r,k) | n | ex(n,M_{r,k}) | fórmula | etiqueta |
|---|---|---|---|---|
| (2,2) | 4,5,6 | 3,4,5 | 3,4,5 | [EXACTO] (fuerza bruta total, no solo shifted) |
| (2,3) | 6 | 10 | 10 | [EXACTO] (fuerza bruta total) |
| (3,2) | 6,7,8 | 10,15,21 | 10,15,21 | [EXACTO] |
| (3,3) | 9,10,11,12 | 56,64,81,100 | 56,64,81,100 | [EXACTO] |
| (4,2) | 8,9,10 | 35,56,84 | 35,56,84 | [EXACTO] |

### 2.3 (r,k) = (4,3): fila completa en el rango no trivial

A=330 en todos los n. B(12)=285, B(13)=385, B(14)=506, B(15)=650.

| n | ex calculado | fórmula | etiqueta | certificado |
|---|---|---|---|---|
| 12 | 330 | 330 | [LITERATURA] Kleitman | - |
| 13 | 385 | 385 | cota inf. [EXACTO] + cota sup. [CONDICIONAL] | `z3_family_13_4_3.txt` (385 aristas, matching 2) + z3 UNSAT >=386 |
| 14 | 506 | 506 | cota inf. [EXACTO] + cota sup. [CONDICIONAL] | `z3_family_14_4_3.txt` (506 aristas, matching 2) + z3 UNSAT >=507 |
| 15 | 650 | 650 | cota inf. [EXACTO] + cota sup. [CONDICIONAL] | `z3_family_15_4_3.txt` (650 aristas, matching 2) + z3 UNSAT >=651 |

Salida clave (`z3_run.log`, recortada):

```
# n=13 r=4 k=3 edges=715 matchings=75075 shifted=1 A=330 B=385 Frankl=440
check >= lo: sat      MODEL size 385
check >= 386: unsat   CERT-SOLVER ex = 385
# n=14 r=4 k=3 edges=1001 matchings=525525 shifted=1 A=330 B=506 Frankl=572
check >= lo: sat      MODEL size 506
check >= 507: unsat   CERT-SOLVER ex = 506
# n=15 r=4 k=3 edges=1365 matchings=2627625 shifted=1 A=330 B=650 Frankl=728
check >= lo: sat      MODEL size 650
check >= 651: unsat   CERT-SOLVER ex = 650
```

Las cotas inferiores están verificadas independientemente con
`verify_family.py`: `size=385/506/650 matching_number=2 ADMISSIBLE`. Las cotas
superiores mejoran la cota general de Frankl `(k-1)C(n-1,r-1)` = 440, 572, 728.

## 3. Certificados y controles

### 3.1 Búsqueda exhaustiva shifted (`emc_exact`)

    g++ -O2 -o emc_exact emc_exact.cpp
    ./emc_exact n r k [node_limit]     # EXACT ... o UNKNOWN

Sin poda heurística: enumera todos los ideales del orden componente a
componente y comprueba `nu <= k-1` exactamente; con tope de nodos informa
UNKNOWN, nunca un valor falso.

### 3.2 Codificación z3 (`emc_z3.py`)

Variables `x_e` por cada `r`-subconjunto; para CADA `k`-matching `M`:
`sum_{e in M} x_e <= k-1`; cardinalidad `sum x_e >= v`; modo `shifted`:
`x_e -> x_f` para `f <= e`. Recuento de matchings comprobado contra
`(1/k!) C(n,r) C(n-r,r) ...`: n=13: 75075, n=14: 525525, n=15: 2627625.

    python3 emc_z3.py n 4 3 timeout_ms 1

### 3.3 Fuerza bruta independiente (`emc_bruteforce.py`)

TODAS las familias (no solo shifted), DP exacto sobre subconjuntos de aristas,
para `C(n,r) <= 20`: control positivo y negativo del enunciado (§1).

### 3.4 Lema de shifting (`check_shifting.py`)

Para TODAS las familias con `C(n,r) <= 15` (n <= 7), la compresión completa
termina en una familia shifted `H'` con `|H'| >= |H|` y `nu(H') <= nu(H)`:
`SHIFTING LEMMA: OK on tested range`, 0 violaciones (y 500 familias aleatorias en n=13, r=4, `check_shifting_random.py`: 0 violaciones). El lema general es
clásico; esto valida su implementación.

## 4. Cómo re-ejecutar

    cd erdos/1020
    g++ -O2 -o emc_exact emc_exact.cpp
    python3 emc_bruteforce.py 20         # control total para C(n,r) <= 20
    python3 check_shifting.py 15        # lema de shifting
    sh run_z3.sh                       # (4,3) n=13,14,15 con z3
    python3 verify_family.py z3_family_13_4_3.txt
    python3 formula_table.py
    python3 obstacles.py

## 5. Qué NO se ha probado

- Las cotas superiores de (4,3) n=13,14,15 son [CONDICIONAL]: z3 devuelve
  UNSAT pero no se ha extraído una prueba independiente y verificable (no hay
  solver SAT con certificados DRAT en el entorno). Las cotas inferiores y los
  valores de §2.2 sí son verificables de forma independiente.
- (4,4), (5,3), (5,4), (6,3)...: [ABIERTO], no decididos.
- Las filas de la literatura no se re-demuestran aquí.
- La búsqueda exhaustiva propia no decidió (4,3) n=12: no terminó en 92 s con
  tope de 2·10^8 nodos (no alcanzado) y se abandonó por presupuesto de CPU.
  Ese caso está cubierto por Kleitman.
- (5,2) n=10: el barrido se detuvo sin terminar (cubierto por EKR).

## 6. Obstáculos exactos

Tabla `obstacles.txt` (espacio bruto, simetría y órbitas de familias, Burnside
exacto sobre tipos de ciclo):

```
 r  k   n   C(n,r)   2^C(n,r)         n!     orbits
 4  3  12      495   10^149.0     10^8.7   10^140.3
 4  3  13      715   10^215.2     10^9.8   10^205.4
 4  3  14     1001   10^301.3    10^10.9   10^290.4
 4  3  15     1365   10^410.9    10^12.1   10^398.8
 4  4  17     2380   10^716.5    10^14.6   10^701.9
 5  3  16     4368  10^1314.9    10^13.3  10^1301.6
```

Incluso cociente por `S_n`, el espacio para (4,3) n=13 tiene ~10^205 órbitas:
la simetría NO lo hace tratable a mano; solo un solver con poda fuerte (z3) lo
decidió.
