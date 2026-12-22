# MINI-INFORME - Port exacto a C++ del barrido de Erdős #699

**Afirmación.** Bajo la cota (B) `n <= j^2`, el barrido exhaustivo exacto para
`j <= 2000` no encuentra ningún contraejemplo de #699 (para `2 <= i < j <= n/2`
existe siempre un primo `p >= i` con `p | gcd(C(n,i), C(n,j))`). El problema
general sigue **ABIERTO**. Para `j <= 1000` los contadores y el digest SHA-256
de las filas coinciden byte a byte con el barrido Python original **[EXACTO]**.

Etiquetas: **[EXACTO]** = reproducido contra un artefacto Python independiente
(mismo digest de filas y mismos contadores); **[EXACTO-C++]** = decidido por el
motor C++ ya verificado en los rangos con referencia, pero sin referencia Python
para ese rango; **[CONDICIONAL]** = heredado del original (cota B, depende de
EEES78); **[ABIERTO]** = sin resolver.

## 1. Qué se ha hecho

- `search699.cpp` (C++17, un fichero): port del barrido con el **mismo dominio,
  los mismos bucles, los mismos lemas Z/P/S/I y los mismos contadores** que
  `src/search699.py` (`triples`, `checked`, `pruned_P/S/I`, `cex` por fila).
- **Decisión exacta sin enteros grandes** (no hay Boost ni cabeceras de GMP en
  la máquina). Se usan valuaciones p-ádicas exactas (Legendre/Kummer):

      v_p(C(n,k)) = sum_{m>=1} ( n/p^m - k/p^m - (n-k)/p^m )

  y, para `p > k`, `p | C(n,k) <=> n mod p < k` (solo el primer dígito base p
  puede acarrear, porque `n mod p^m >= n mod p` para todo m). Todo en enteros.
- **Por qué basta escanear `p` en `[i,j]`** (con filtros y `i` en el rango
  comprobado `i <= min(j-1, n-prevprime(n), r0)`, siendo `r0` el menor `r >= 2`
  con `lpf(n-r) > j`): si `p > j` y `p | C(n,i)`, como `p > i` se tiene
  `n mod p = r < i` y `p | n-r`. Para `r = 0,1`, el filtro S garantiza que `n` y
  `n-1` son `j`-suaves; para `2 <= r < r0`, contradice la minimalidad de `r0`.
  Luego no hay testigo `p > j`, y el testigo (si existe) está en `[i,j]`
  (variante `ge`) o `(i,j]` (`gt`). Con `--no-filters` se escanea **todo** primo
  `p` en `[i,n]`, que es la definición literal.
- `--threads T`: paralelización por bloques de `n` con reparto dinámico y fusión
  **en orden de bloque**, así que el JSON (salvo `elapsed_s`) no depende de `T`
  ni del reparto. `--n-lo/--n-hi` + `--state-in/--state-out` permiten reanudar
  por rangos (las filas son sumables).
- Salida JSON con los campos del original (`triples_total`, `checked`,
  `pruned_*`, `counterexamples`, `rows_digest_sha256`, `rows` con `--rows`) más
  `engine`, `threads`, `n_range`, `prime_tests` y `nodes_decided`.

## 2. Comandos exactos

    cd erdos/699/cpp
    g++ -O3 -std=c++17 -pthread -o build/search699 search699.cpp
    ./build/search699 --selftest
    bash run_tests.sh                       # suite completa, ~12 s

    ./build/search699 --J 1000 --rows --threads 4
    ./build/search699 --J 2000 --rows --threads 4
    ./build/search699 --J 100 --variant gt --rows
    ./build/search699 --J 100 --no-filters
    ./build/search699 --literal-scan 30
    ./build/search699 --decide 28 5 14
    ./build/search699 --audit 16

## 3. Salidas clave y tiempos

Máquina: 16 vCPU, 14 GiB, carga ~10 de otros workers; se usaron como máximo 4
hilos. `elapsed_s` incluye criba, como el `elapsed_s` de Python.

| J | Python (s) | C++ 1 hilo (s) | C++ 4 hilos (s) | casos (triples) | nodos decididos | cex | digest de filas |
|---|---|---|---|---|---|---|---|
| 100 | 0.127 | 0.009 | - | 24 174 150 | 65 272 | 0 | `da416a11...` |
| 200 | 1.19 | 0.075 | - | 393 363 300 | 520 287 | 0 | `174bd3f4...` |
| 500 | 35.04 | 1.228 | - | 15 521 020 750 | 7 894 226 | 0 | `1e1c752f...` |
| 1000 | 507.74 | 10.344 | 2.77 | 249 167 416 500 | 61 313 735 | 0 | `1e872acb...` |
| 2000 | ~2 h [estimado, README] | - | 23.6 | 3 993 336 333 000 | 478 371 564 | 0 | `4ad3db3d...` [EXACTO-C++] |

Los cinco digests de `J <= 1000` (más `gt` J=100 y `mult` 2,3) son **idénticos**
a los artefactos Python de `../out/`: `da416a11...` (J=100), `174bd3f4...`
(J=200), `1e1c752f...` (J=500), `1e872acb...` (J=1000), `a885aa3c...`
(gt J=100), `547d568b...` (mult 2), `028a616e...` (mult 3). El digest cubre las
9 componentes de cada fila `j = 2..J`, así que es igualdad fila a fila, no solo
de totales.

Aceleración medida: 14x (J=100), 16x (J=200), 28x (J=500), 49x en 1 hilo y
183x con 4 hilos (J=1000). J=2000: 23.6 s con 4 hilos (396% CPU), 41 436 KB de
memoria pico; el README del original estimaba ~2 h y ~300 MB en Python.

Detalle J=1000 (4 hilos): `pruned_P = 48 893 687 761`, `pruned_S =
199 915 269 225`, `pruned_I = 297 145 779`, `prime_tests = 117 189 375`,
`counterexample_count = 0`.
Detalle J=2000: `pruned_P = 744 409 104 059`, `pruned_S = 3 245 676 146 471`,
`pruned_I = 2 772 710 906`, `prime_tests = 930 886 768`,
`counterexample_count = 0`.

## 4. Verificación (`bash run_tests.sh`, exit 0, log `logs/tests.log`)

1. `--selftest`: identidad `binom_divisible == (v_p > 0)` para `n,k <= 300`;
   `ceil_sqrt` exacto 1..100000; criba/prev/lpf; BigNat (`2^64`,
   `999999937^2`); vectores FIPS de SHA-256; `g = 1080`, `30`, `1` en los
   controles.
2. Reproducción de los 6 digests frente a `../out/*.json` (§3).
3. Control `p > i`, J=100: exactamente `[(10,3,5,12), (16,2,6,8),
   (28,3,14,36), (28,5,14,1080)]` (los 4 del README, incluido el de la página).
4. Filtros vs fuerza bruta (`--no-filters`) para J=20, 50 y 100, variantes `ge`
   y `gt`, contra los artefactos Python: mismas listas de contraejemplos y
   mismo `triples_total`.
5. `decide()` del C++ vs `search699.decide()` original en 400 triples
   aleatorios (semilla 20261222) x 2 variantes: 0 discrepancias (incluye `i=1`
   y el dominio literal `j <= n`).
6. Dominio literal `i<j<=n`: primero `(4,1,4) g=1`, aparece `(10,6,7) g=30`
   (828 contraejemplos con `n <= 30`).
7. Auditoría exhaustiva `j <= 16` con factorización completa del gcd:
   14 400 triples, 0 contraejemplos (el V6 del original).
8. Determinismo: J=200 con 4 hilos da el mismo digest que con 1 hilo.
9. Checkpoint: `[4,5000] + [5001,10000]` fusionado == corrida completa (digest).
10. J=1000 contra el artefacto Python de `../out/sweep_J1000_ge.json`.

## 5. Qué NO se ha probado / límites

- **No se ha resuelto #699** [ABIERTO]; solo se amplía el barrido exacto.
- `j > 2000` no se ha ejecutado. J=2000 **[EXACTO-C++]** no tiene artefacto
  Python con el que comparar (costaría ~2 h); el mismo motor reproduce todos
  los digests con referencia hasta J=1000.
- La cota `n <= j^2` sigue siendo **[CONDICIONAL]** en EEES78, heredada del
  original (aquí no se re-prueba).
- La equivalencia con el criterio del Python no se comprueba gcd a gcd con
  enteros gigantes en todos los triples: se apoya en (a) digests de filas
  idénticos, (b) `decide` en 400 triples, (c) auditoría j<=16 con factorización
  completa y (d) fuerza bruta vs filtros. Las `g` de los contraejemplos se
  obtienen factorizando el gcd (`p^min(vp)`, BigNat exacto) y coinciden con las
  de Python en J=50/100.
- Tiempos medidos con carga de otros workers en la máquina: son cotas
  conservadoras, no un benchmark en máquina vacía.

## 6. Ficheros

- `erdos/699/cpp/search699.cpp` - implementación y CLI.
- `erdos/699/cpp/run_tests.sh` - suite; `compare_json.py`,
  `compare_digest.py`, `check_gt_control.py`, `check_decide.py` - auxiliares.
- `erdos/699/cpp/probe_witness.py` - sonda usada para validar el diseño
  (distancia al testigo: 1.72 pruebas/triple en J=100, 1.77 en J=200, 0
  triples sin testigo en [i,j]).
- `erdos/699/cpp/logs/` - `tests.log`, `cy_*.json`, `state_*.txt`,
  `cy_J2000_timev.txt`.

## Resumen (una frase)

El port C++ exacto reproduce los digests de Python hasta J=1000 (183x más
rápido con 4 hilos) y extiende el barrido a J=2000 en 23.6 s con 0
contraejemplos, sin resolver el problema general.
