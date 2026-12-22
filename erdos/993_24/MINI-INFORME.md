# MINI-INFORME -- Erdos #993: n = 24 decidido con pool filtrado por relevancia

Fecha: 2026-12-22. Directorio de trabajo: `erdos/993_24/` (creado para esta tarea).
Se lee `erdos/993_22/` sin modificarlo. Maquina: 16 nucleos, 14 GiB de RAM
(~7 GiB disponibles durante los barridos), g++ 16.2.1.

## 1. Afirmacion

Para todo arbol o bosque finito `T`, la sucesion `i_k(T)` de conjuntos
independientes de vertices de tamano `k` es **unimodal** en sentido no estricto:
existe `m` con `i_0 <= ... <= i_m >= i_{m+1} >= ...`.

## 2. Resultado

**PROBADO por calculo exhaustivo (no por demostracion general):**

- **n = 24 (arboles)**: los 39 299 897 arboles libres (= A000055(24)) tienen
  polinomio de independencia unimodal. **0 contraejemplos.**
  Reparto por centro unico: 19 764 010 con centro-vertice + 19 535 887 con
  centro-arista.
- **n = 24 (bosques)**: 90 328 674 bosques (= A005195(24)), todos unimodales.
- La tabla completa n = 1..24 reproduce A000055(n) y la transformada de Euler
  (A005195) en **todos** los tamanos, con 0 no-unimodales.
- **Control a escala n = 23**: reproduce exactamente `993_22` (los 23 recuentos
  libres, los repartos uni/bi y los 23 recuentos de bosques) con 1.72 GiB en
  vez de 7.88 GiB.

| n | arboles libres | A000055 | bosques | Euler/A005195 | unimodal |
|--:|--:|--:|--:|--:|:--|
| 23 | 14 828 074 | 14 828 074 | 34 402 932 | 34 402 932 | si |
| 24 | 39 299 897 | 39 299 897 | 90 328 674 | 90 328 674 | si |

## 3. Metodo (exacto, sin hashes ni punto flotante)

1. **Filtro de relevancia (streaming por centro, lo decisivo).** Una rama de
   tamano `s` y altura `h` que aparece en un centro de tamano `n <= M` necesita
   una pareja de altura `>= h`, es decir, al menos `h+1` vertices mas:
   - centro-vertice: las ramas suman `n-1`, luego `s + (h+1) <= n-1`;
   - centro-arista: las dos mitades suman `n`, luego `s + (h+1) <= n`.
   En ambos casos `h <= n-1-s <= M-1-s`. Solo se almacena esa parte del pool.
2. **El conjunto guardado es cerrado por hijos**: si un arbol de tamano `s` y
   altura `h` se guarda, un hijo de tamano `t < s` tiene altura
   `h' <= h-1 <= M-2-s <= M-1-t`. Por tanto el mismo recorrido de
   multiconjuntos genera *todos* los arboles relevantes (no se pierde ninguno).
3. Todo arbol necesario para un centro de tamano `n <= M` esta presente, asi
   que `--focus M` decide **todos** los tamanos `<= M`, no solo `M`.
4. Para M = 24 el pool pasa de 187 746 219 arboles enraizados (tamanos <= 22,
   A000081) a **1 393 747**, con arena de 0.12 GiB. El pool de tamano M-1 queda
   excluido automaticamente (la cota da `h <= 0`, imposible).
5. **Estructuras compactas**: registro de 8 bytes (`u32 off; u8 lenA, lenP,
   height, size`), con A y P en un unico bloque contiguo `[off, off+lenA+lenP)`;
   arena por trozos de 256 MiB que nunca parte un polinomio ni realloca; una
   segunda arena igual para los polinomios de los arboles libres (evita el pico
   de realloc de los `vector`).
6. Enumeracion por centro y poda identicas a `trees_scan2` (993_22): no cambia
   la matematica, solo que se guarda.

## 4. Certificado y controles adversariales

- `./trees_scan3 --selftest` imprime `SELFTEST OK`: para TODO arbol enraizado de
  n <= 10 comprueba (a) DP == fuerza bruta sobre 2^n subconjuntos, (b) caminos
  `i_k = C(n-k+1,k)` y estrellas, (c) recuentos A000081/A000055, (d) que la
  enumeracion por centro coincide como conjunto, sin duplicados y con el mismo
  polinomio con la canonizacion independiente min-sobre-todas-las-raices (AHU),
  y (e) que el predicado de unimodalidad rechaza `[1,2,1,2]`, `[2,1,2]`,
  `[1,3,2,3]` y acepta `[1,2,3,2,1]`, `[1,1,1]`, `[1,3,2,2]`.
- **Control a escala**: `./trees_scan3 --focus 23 23` reproduce linea a linea
  los recuentos de `993_22` (A000055(1..23), uni/bi y bosques).
- **Control positivo de la deteccion**: `trees_scan3_mut.cpp` es una copia con
  un polinomio de centro corrompido a `1 2 1 2`; el escaner imprime
  `COUNTEREXAMPLE tree n=8 poly=1 2 1 2` y sale con codigo 1.
- `python3 verify.py 24` (copia del verificador independiente de 993_22,
  enteros exactos de Python, AHU + fuerza bruta para n <= 8) da
  `24 743724984 39299897 90328674`.
- **Hallazgo adversarial**: la constante `OEIS_A000055[24] = 39 548 357` del
  programa de 993_22 es **erronea**; el valor exacto es 39 299 897
  (formula de desenraizamiento `T = R - (R^2 - R(x^2))/2` con
  A000081(24) = 743 724 984, confirmada por el recuento exhaustivo por centro).
  No afecta a 993_22 porque aquel programa solo llegaba a M = 23 y nunca uso el
  indice 24. Aqui esta corregido.

## 5. Reproducir (comandos exactos)

```sh
cd /home/alexis/Documentos/git/General/erdos/993_24
g++ -O3 -march=native -Wall -Wextra -o trees_scan3 trees_scan3.cpp
./trees_scan3 --selftest                    # SELFTEST OK
./trees_scan3 --focus 23 23                 # control: identico a 993_22; 1.72 GiB
./trees_scan3 --focus --no-forests 24 24    # arboles n=24; 35.36 s; 0.14 GiB
./trees_scan3 --focus 24 24                 # arboles + bosques n=24; 46.96 s; 4.44 GiB
python3 verify.py 24                        # recuentos independientes
g++ -O3 -march=native -o trees_scan3_mut trees_scan3_mut.cpp
./trees_scan3_mut --focus --no-forests 8 8  # control positivo: COUNTEREXAMPLE, exit 1
```

Salida clave del barrido n = 24 (`run24_full.txt`):

```
n=24 rooted=19764010(kept) free=39299897 expected_free=39299897 uni=19764010 bi=19535887 oeis_free=39299897 time=38.39s
trees:   all trees in range unimodal
pool: 1393747 rooted trees, arena 0.12 GiB, peak RSS so far 4.10 GiB
forests (multisets of free trees, 63242256 types):
  n=24 forests=90328674 expected=90328674 OK
forests: all forests in range unimodal
total time=46.46s  peak RSS=4.44 GiB
```

## 6. Memoria pico y tiempo

| comando | tiempo | pico RSS |
|---|--:|--:|
| 993_22: `./trees_scan2 23 23` (pool completo) | 42.57 s | 7.88 GiB |
| `./trees_scan3 --focus 23 23` (control, arboles+bosques) | 17.35 s | 1.72 GiB |
| `./trees_scan3 --focus --no-forests 24 24` (solo arboles) | 35.36 s | 0.14 GiB |
| `./trees_scan3 --focus 24 24` (arboles+bosques) | 46.96 s | 4.44 GiB |

Pico medido con `getrusage(RUSAGE_SELF)` y, de forma independiente, con
`/usr/bin/time -v` (coinciden). El barrido de arboles de n = 24 usa 0.14 GiB
frente a los 7.88 GiB que pedia n = 23 con el pool global; el unico coste grande
que queda es guardar un polinomio por arbol libre para el barrido de bosques
(63 242 256 tipos), que es lo que lleva la corrida completa a 4.44 GiB. Con los
~7 GiB de otros procesos, 4.44 + 7 = 11.4 GiB < 14 GiB.

## 7. Que NO se ha probado

- No se demuestra el teorema para todo n: es un rango finito, n <= 24.
- No se ha verificado A000081(24) = 743 724 984 por enumeracion completa en esta
  maquina (requeriria el pool global de tamano 23); se verifica por la recurrencia
  exacta de Euler (verify.py) y coincide con OEIS. El recuento de arboles
  enraizados del barrido focalizado es **parcial** (solo lo guardado/relevante).
- Los valores OEIS estan escritos en el codigo (sin red); n = 24 se contrasta con
  la formula exacta de desenraizamiento y la transformada de Euler, y con la
  tabla OEIS hasta n = 23 del trabajo anterior.
- No se prueba la conjetura general; la prueba anunciada en 2026 es LITERATURA no
  verificada aqui.
- No se ataca la otra pregunta de [AMSE87] (alcanzabilidad de todo patron).
- No se ha intentado n = 25 (posible con el filtro para arboles, no medido).

## 8. Etiquetas

- **PROBADO** (por calculo exhaustivo): todo arbol y bosque con <= 24 vertices
  es unimodal; 0 contraejemplos.
- **EXACTO**: aritmetica entera (u32/u64/__int128), multiconjuntos sin
  duplicados, centro unico, parejas de mitades, sin hashes.
- **LITERATURA**: A000081/A000055/A005195 (OEIS); [AMSE87]; [Sc81]; la prueba
  anunciada de 2026 no verificada.
- **ABIERTO**: el caso general.

## 9. Resumen (una frase)

Con un pool filtrado por relevancia (1 393 747 arboles enraizados en vez de
187 746 219), registros de 8 bytes y arenas por trozos, se decide
exhaustivamente n = 24 para arboles (39 299 897 = A000055(24)) y bosques
(90 328 674 = A005195(24)) sin contraejemplos a la unimodalidad: 0.14 GiB para
arboles y 4.44 GiB con bosques, frente a los 7.88 GiB que costaba n = 23 antes.
