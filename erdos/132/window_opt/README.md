# Erdős #132 · `window_opt` — optimización del motor de lentes

**TL;DR.** El motor optimizado visita exactamente los mismos nodos y decide
exactamente los mismos casos que el original, **2.2× más rápido en tiempo de
reloj (16 hilos) y 2.6× por núcleo**; frente al `lensc3.c` anterior a NARROW,
**3.4×**. No se alcanza el objetivo de 5× y (12,6) **NO** baja de 10 h
(extrapolación ≈ 34–36 h). Todos los números son medidas en este hardware; el
barrido completo NO se ha lanzado.

## Hardware

AMD Ryzen 7 4800H (Zen 2): **8 núcleos físicos / 16 hilos SMT**, 8 MiB de L3,
gcc 16.2.1, OpenMP. (El README de `../window_prune` dice "16 núcleos"; son
hilos, no núcleos.)

## Referencia y motor optimizado

| motor | qué es |
|---|---|
| `lensc_ref.c` | copia **sin modificar** de `../window_prune/lensc5.c` (NARROW + PENT + CLQ3) |
| `lensc_opt3.c` | motor optimizado, generado por `build.sh` |

Caso de referencia (12,6): perfil `(1,13,13,13,13,13)`, `cap=200000`,
`eps_bits=40`, aritmética exacta de punto fijo con denominador 2^60.

## Perfil del cuello de botella (motor original)

Instrumentación propia con `__rdtsc` (no hay `perf` y no se instala nada),
50 casos de (12,6), 1 hilo, 452 348 nodos, en ciclos por nodo:

| sección | ref | 1ª pasada opt. | % del total ref |
|---|---:|---:|---:|
| NARROW total | 14 381 | 9 548 | 32 % |
| · posiciones | 6 806 | 1 870 | 15 % |
| · bucle de pares | 6 769 | 6 820 | 15 % |
| posiciones/poss de prune | 13 131 | 3 032 | 30 % |
| matching | 2 440 | 1 786 | 6 % |
| clique 2 clases | 3 994 | 1 877 | 9 % |
| pentágono | 2 162 | 828 | 5 % |
| clique 3 clases | 4 463 | 1 833 | 10 % |
| bucle vecino común | 1 106 | 964 | 2 % |
| desigualdad triangular | 1 001 | 1 041 | 2 % |
| **prune completo** | **44 452** | **21 148** | 100 % |

El cuello principal era `isqrt128` (Newton con divisiones de 128 bits) y el
trabajo duplicado entre NARROW y el resto de `prune`.

## Optimizaciones (ninguna cambia una condición de poda)

1. **Raíz cuadrada entera exacta** (`isqrt128`): estimación con la `sqrt` x87
   (mantisa de 64 bits) y corrección exacta con multiplicaciones de 128 bits.
   Microbenchmark: 7.85× y 0 discrepancias frente a Newton.
2. **Reutilización de NARROW**: `narrow_pass` devuelve posiciones, `d2` y
   máscaras de clases de su punto fijo; `prune` las consume en vez de
   recalcularlas. Verificado nodo a nodo con `-DCHECK_REUSE`, que recalcula
   cada valor por el camino original y aborta si difiere.
3. **Multiplicaciones 64×64→128** en `isq`: todos los operandos están
   acotados por D = 2^60, así que caben en `int64`.
4. **Comparaciones en 64 bits** en los bucles de máscara (extremos ≤ 2^61).
5. **Matching**: bitset por clase en vez de búsqueda lineal sobre los 66
   pares; misma semántica exacta, incluida la rareza de capacidad del original.
6. **Cliques** (2 clases, pentágono, 3 clases) y bucle de vecino común:
   adyacencia por máscara exacta + DP de subconjuntos; ya no se rellena `poss[]`.

Ablación: las multiplicaciones 64×64 aportan ~4 %; un NARROW incremental con
caché de rondas se implementó y se **descartó** (3.4 s frente a 3.3 s: la
mayoría de nodos convergen en una sola ronda). PGO
(`-fprofile-generate`/`-fprofile-use`) se probó: sin mejora (2.6 s igual).

## Equivalencia verificada (nodo a nodo)

`python3 equiv.py ./lensc_ref ./lensc_opt3` compara las líneas
SUMMARY/SURVIVOR/CAP con el tiempo normalizado:

| conjunto | nodos ref = opt | supervivientes |
|---|---:|---:|
| k=3 (23 casos) | 1 345 | 0 |
| k=4 (3 372 casos) | 903 368 | 0 |
| (10,5), los 128 casos | 214 326 | 0 |
| octágono regular (control +) | 1 839 | 9 |
| triángulos pegados (control +) | 189 | 2 |
| (12,6), 300 órbitas | 2 218 690 | 0 |
| (12,6), 50 casos | 452 348 | 0 |
| case298 (esquina degenerada, eps 52) | 11 951 | 0 |

Resultado: **EQUIVALENCE: PASS**, y además `lensc_check3` (compilado con
`-DCHECK_REUSE`) no aborta en ninguno de esos conjuntos: cada valor
reutilizado coincide bit a bit con el recalculado por el camino original.
Los recuentos de nodos y de supervivientes coinciden exactamente, no sólo el
veredicto.

## Aceleración medida

Mediana de 3 repeticiones (el reloj de la máquina deriva ±10 % entre tandas;
las tres medidas están en `logs/`):

| prueba | referencia | optimizado | aceleración |
|---|---:|---:|---:|
| sample300 (12,6), 16 hilos | 4.0 s | 1.8 s | **2.2×** |
| 50 casos (12,6), 1 hilo | 6.9 s | 2.7 s | **2.6×** |
| `lensc3.c` (sin NARROW), sample300, 16 hilos | 6.2 s | 1.8 s | **3.4×** |

Rendimiento: **0.555e6 → 1.233e6 nodos/s** (16 hilos) y **65.6k → 167.5k
nodos/s** (1 hilo).

Extrapolación de (12,6): 1.61e11 nodos / 1.233e6 nodos/s = 1.31e5 s
≈ **36 h**. El README original daba 37 h con su tasa optimista (1.2e6) y 84 h
con la medida (0.53e6): el motor optimizado está ya en la tasa "optimista".
**No se baja de 10 h**: haría falta ≈4.5e6 nodos/s, 3.6× más.

## ¿Compensa un port del bucle caliente a Rust con SIMD?

No se ha hecho y los datos no lo justifican: el bucle caliente es aritmética
escalar exacta de 64×64→128 e intervalos ramificados, y este Zen 2 sólo tiene
AVX2, sin multiplicación 64×64→128 vectorial. Un port a Rust produciría las
mismas operaciones escalares (misma calidad de código), sin ganancia SIMD.

## Qué NO se ha probado

- El barrido completo de (12,6) (días): sólo se extrapola la tasa.
- El barrido completo de (10,5) (111 949 órbitas); sí los 128 casos difíciles.
- (11,5) y (13,6).
- La variante sin Hopf-Pannwitz (`-DHP=0`) ni otras combinaciones de defines.
- La equivalencia es empírica sobre ~3.8M nodos, no una prueba formal.

## Reproducir

    sh build.sh
    python3 equiv.py ./lensc_ref ./lensc_opt3
    ./lensc_ref  search sample300.txt 5 13 13 13 13 13 200000 40 1 -1 16 0
    ./lensc_opt3 search sample300.txt 5 13 13 13 13 13 200000 40 1 -1 16 0
    ./lensc_ref  search cases_k6_random.txt 5 13 13 13 13 13 200000 40 1 -1 1 0
    ./lensc_opt3 search cases_k6_random.txt 5 13 13 13 13 13 200000 40 1 -1 1 0

Salidas exactas: `logs/equiv.log`, `logs/bench_16t.log`, `logs/bench_1t.log`.

Ficheros: `build.sh` (cadena completa), `patch_opt.py`, `patch_muls.py`,
`patch_opt3.py` (transformaciones sobre `lensc_ref.c`), `equiv.py` (arnés de
equivalencia), `lensc_ref.c` (referencia intacta), `lensc_opt3.c` (resultado),
`lensc_ref`/`lensc_opt3`/`lensc_check3` (binarios), casos de prueba copiados
de `../window`, `../window_close` y `../window_prune`.

---

**Una frase.** El motor optimizado decide exactamente los mismos casos
2.2–2.6× más rápido (3.4× frente a `lensc3.c`), pero (12,6) sigue en ~36 h:
no se alcanza ni 5× ni 10 h.
