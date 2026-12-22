# MINI-INFORME -- Erdos #993, n = 22 y n = 23 con memoria acotada

Fecha: 2026-12-22. Directorio de trabajo: `erdos/993_22/` (creado para esta tarea).
Se lee `erdos/993/` sin modificarlo. Maquina: 16 nucleos, 14 GiB de RAM
(otros procesos ocupaban ~7 GiB durante los barridos), g++ 16.2.1.

## 1. Afirmacion

Para todo arbol o bosque finito `T`, la sucesion `i_k(T)` de conjuntos
independientes de vertices de tamano `k` es **unimodal** en sentido no estricto:
existe `m` con `i_0 <= ... <= i_m >= i_{m+1} >= ...`.

## 2. Resultado

**PROBADO por calculo exhaustivo (no por demostracion general):**

- **n = 22**: los 5 623 756 arboles libres (= A000055(22)) tienen polinomio de
  independencia unimodal. **0 contraejemplos.**
  Recuento de arboles enraizados: 97 055 181 = A000081(22) (enumeracion
  completa, sin poda). Bosques: 13 184 156, tambien todos unimodales.
- **n = 23**: los 14 828 074 arboles libres (= A000055(23)) son unimodales.
  **0 contraejemplos.** Bosques: 34 402 932, todos unimodales.
- n <= 21 se reproduce exactamente lo ya establecido en `erdos/993/`
  (A000055/A005195), y ahora con 2.48 GiB en vez de 8.04 GiB.

| n | arboles libres | A000055 | bosques | Euler/A005195 | unimodal |
|--:|--:|--:|--:|--:|:--|
| 21 | 2 144 505 | 2 144 505 | 5 086 638 | 5 086 638 | si |
| 22 | 5 623 756 | 5 623 756 | 13 184 156 | 13 184 156 | si |
| 23 | 14 828 074 | 14 828 074 | 34 402 932 | 34 402 932 | si |

## 3. Metodo (todo exacto, sin hashes ni punto flotante)

1. **Pool compacto**: por cada arbol enraizado solo se guardan `A_v`, `P_v`
   (polinomio con la raiz excluida / total), altura y tamano: registro de
   12 bytes (`u32 offA, offP; u8 lenA, lenP, height, size`) y coeficientes
   `u32` en una arena por trozos de 256 MiB (nunca se realoca un polinomio).
2. **Generacion canonica**: cada arbol enraizado es un multiconjunto de hijos
   con indices no decrecientes; cada multiconjunto exactamente una vez.
   `A_v = prod P_hijo`, `B_v = x*prod A_hijo`, `P_v = A_v + B_v`.
3. **Arboles libres sin deduplicacion ni cadenas canonicas**: un arbol libre
   tiene centro unico. Centro = vertice <-> la presentacion enraizada tiene
   las dos alturas de rama maximas iguales (`h1 == h2`). Centro = arista <->
   par no ordenado de mitades enraizadas de igual altura; su polinomio es
   `P1*P2 - B1*B2` con `B = P - A`. Cada arbol libre aparece exactamente una
   vez por construccion (no se compara nada).
4. **Memoria**: no se almacena el tamano mayor que se decide. Con poda, en
   `n = M` se omite ademas el pool de `M-1`: un hijo de tamano `M-1` seria la
   unica rama (suma `M-1`), luego `h1 > h2` siempre y su polinomio no se usa;
   tampoco puede formar pareja bicentrica (la mitad de tamano 1 tiene altura 0
   y ningun arbol de `M-1 >= 2` vertices tiene altura 0).
5. **Poda**: en `n = M`, si `h1 > h2` y quedan `r` vertices con `r <= h1`, no
   puede aparecer otra rama de altura `>= h1` (altura maxima `r-1`) y la rama
   se descarta. La bandera de poda solo se aplica al tamano que se decide.

## 4. Certificado y controles adversariales

- `./trees_scan2 --selftest` imprime `SELFTEST OK`. Para TODO arbol enraizado
  de n <= 10 comprueba: (a) DP == fuerza bruta sobre 2^n subconjuntos;
  (b) caminos `i_k = C(n-k+1,k)` y estrellas `1, s+1, C(s,2), ...`;
  (c) recuentos A000081/A000055; (d) que la enumeracion por centro coincide
  **como conjunto, sin duplicados y con el mismo polinomio** con la
  canonizacion independiente min-sobre-todas-las-raices (AHU); (e) el
  predicado de unimodalidad rechaza `[1,2,1,2]`, `[2,1,2]`, `[1,3,2,3]` y
  acepta `[1,2,3,2,1]`, `[1,1,1]`, `[1,3,2,2]`.
- Recuentos = OEIS: A000081 (enraizados), A000055 (libres), y la transformada
  de Euler exacta (A005195) para bosques; ademas la formula de
  desenraizamiento `T = R - (R^2 - R(x^2))/2` coincide con lo enumerado.
- `verify.py` (copia independiente de `erdos/993/verify.py`, enteros exactos
  de Python) reproduce n=21,22,23: enraizados 35 221 832 / 97 055 181 /
  268 282 855, libres 2 144 505 / 5 623 756 / 14 828 074, bosques
  5 086 638 / 13 184 156 / 34 402 932 (`verify23.txt`).
- los recuentos de n <= 21 coinciden con `erdos/993/run21.txt` (misma
  implementacion anterior, 8.04 GiB).
- En n = 22 coinciden la version sin poda (enumeracion completa, control
  A000081(22)) y la version con poda (mismo numero de arboles libres).
- n = 23: A000055(23) y `expected_free` (formula exacta) dan 14 828 074, y la
  suma centro-vertice + centro-arista (7 462 542 + 7 365 532) da lo mismo.

## 5. Reproducir (comandos exactos)

```sh
cd erdos/993_22
g++ -O3 -march=native -Wall -Wextra -o trees_scan2 trees_scan2.cpp
./trees_scan2 --selftest          # SELFTEST OK
./trees_scan2 23 23               # decide n=23; 42.6 s; 7.88 GiB
./trees_scan2 --no-prune 22 22    # decide n=22 con recuento completo; 29.5 s; 6.97 GiB
python3 verify.py 23             # recuentos independientes
```

`run23.txt`, `run22_full.txt`, `run22_pruned2.txt`, `run21_new.txt` y
`verify23.txt` contienen las salidas.

## 6. Memoria pico y tiempo

| comando | tiempo | pico RSS |
|---|--:|--:|
| `./trees_scan2 --no-prune 22 22` | 29.45 s | 6.97 GiB |
| `./trees_scan2 22 22` | 13.17 s | 2.87 GiB |
| `./trees_scan2 23 23` | 42.57 s | 7.88 GiB |
| `./trees_scan2 --no-prune 1 21` | 10.70 s | 2.48 GiB |
| `./trees_scan2 --selftest` | 0.01 s | 0.01 GiB |

Pico medido con `getrusage(RUSAGE_SELF)`. Comparacion: la implementacion
anterior gastaba 8.04 GiB solo en n = 21 (aqui 2.48 GiB, ~4x menos) y
extrapolaba ~22 GB para n = 22; aqui n = 22 pide 6.97 GiB. n = 23 sin la
optimizacion del pool pediria ~18.6 GiB (5.51 GiB del pool <= 21 + ~10.9 GiB
de polinomios de tamano 22 + 1.8 GiB de registros) y no cabria en 14 GiB.

## 7. Que NO se ha probado

- No se demuestra el teorema para todo n: es un rango finito, n <= 23.
- En n = 23 el recuento de arboles enraizados es **parcial** (poda,
  7 462 542): no se comprobo A000081(23) = 268 282 855 por enumeracion
  completa en esta maquina (pediria el pool de tamano 22, ~18.6 GiB). El
  control de n = 23 es A000055(23), `expected_free` y los bosques.
- Los terminos de OEIS 22 y 23 no se contrastaron con la base OEIS en linea
  (sin red); se contrastan con las formulas exactas de desenraizamiento y la
  transformada de Euler, y con los valores OEIS hasta 21.
- No se ha verificado la prueba anunciada en 2026 (LITERATURA); el caso
  general sigue ABIERTO.
- No se aborda la otra pregunta de [AMSE87] (alcanzabilidad de todo patron).

## 8. Etiquetas

- **PROBADO** (por calculo exhaustivo): todo arbol y bosque con <= 23
  vertices es unimodal; 0 contraejemplos.
- **EXACTO**: aritmetica entera (`u32/u64/__int128`), generacion de
  multiconjuntos sin duplicados, centro unico, parejas de mitades, sin hashes.
- **LITERATURA**: A000081/A000055/A005195 (OEIS); [AMSE87]; [Sc81]; la prueba
  anunciada de 2026 no verificada.
- **ABIERTO**: el caso general.

## 9. Resumen (una frase)

Con un pool compacto y enumeracion estructural por centro se decide
exhaustivamente n = 22 (5 623 756 arboles, recuento completo 97 055 181) y
n = 23 (14 828 074 arboles) sin contraejemplos a la unimodalidad, en 6.97 y
7.88 GiB de pico y 29 y 43 segundos respectivamente.
