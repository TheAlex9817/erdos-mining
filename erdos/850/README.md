# Erdős #850 (Erdős–Woods, k=2) — búsqueda computacional exacta

## Afirmación

Para `N = 4·10^8` no existe ningún par `1 <= x < y <= N-2` tal que
`rad(x)=rad(y)`, `rad(x+1)=rad(y+1)` y `rad(x+2)=rad(y+2)`, donde `rad`
es el radical (producto de los primos distintos). Esto NO resuelve el
problema general: no excluye soluciones con `y > N`.

## Problema

Firma `S(n) = (rad(n), rad(n+1), rad(n+2))`; se pregunta si existen
`n != n'` con `S(n) = S(n')`. Es el caso k=2 de la conjetura de
Erdős–Woods (erdosproblems.com/850; ver `../survey/pages/850.txt`).

- k=1: hay ejemplos conocidos: la familia `x=2(2^r-1), y=x(x+2)` y el par
  `(75,1215)` de Makowski. [LITERATURA]
- Con una forma fuerte de ABC (Baker), Shorey–Tijdeman demuestran que la
  respuesta al problema original es negativa. [LITERATURA]
- Sin ABC: [ABIERTO]

## Método (EXACTO)

`erdos850.c`:

1. Criba de radicales hasta N.
2. Hash de 32 bits de cada firma `S(n)`; se ordenan con radix sort.
3. Solo las clases de hash con >= 2 elementos pueden contener una
   colisión, porque firma igual => hash igual.
4. Se recogen esos `n` y se comparan TODOS los pares de cada clase con
   los tres radicales exactos; los falsos positivos del hash caen aquí.

Por tanto la lista de colisiones es completa para `n <= N-2`.

El modo `lean` libera el array de radicales antes de ordenar y lo
recalcula después: pico de memoria `8N` bytes en vez de `12N`.

## Controles

`./erdos850 --selftest`:

- criba vs división por tentativas hasta 4096: OK
- pipeline vs fuerza bruta (M=4096) con hash bueno / débil / constante: OK
- colisión inyectada a mano en (1000,3000): encontrada: OK

Otros controles:

- `python3 brute_check.py 2000000`: implementación independiente
  (criba de menor factor primo en Python) coincide con la de C.
- Pares k=1 conocidos `(75,1215)` y `(14,224)`: coinciden en los offsets
  0 y 1 pero NO en el 2 (no son soluciones k=2), como debe ser.
- 1000 posiciones pseudoaleatorias (semilla fija) de la criba grande
  contra división por tentativas: 0 discrepancias en cada N.

## Cómo re-ejecutar

    cd erdos/850
    ./run.sh 400000000

o directamente:

    gcc -O2 -march=native -o erdos850 erdos850.c
    ./erdos850 --selftest
    ./erdos850 400000000

## Qué NO se ha probado

- No se excluye una colisión con `y > N`: el problema general sigue
  abierto.
- Solo se consideran enteros positivos (convención del problema).
- El rango cubierto es `n <= N-2` (las dos últimas firmas necesitarían
  `rad(N+1)` y `rad(N+2)`).
- La afirmación condicional a ABC es literatura; aquí no se prueba.

## Etiquetas

- PROBADO/EXACTO: ausencia de colisión para `n <= N-2`, `N = 4·10^8`
  (búsqueda exhaustiva en ese rango; la corrección del buscador se
  respalda con los controles).
- LITERATURA: ejemplos k=1; resultado negativo bajo ABC fuerte
  (Shorey–Tijdeman).
- ABIERTO: existencia de alguna colisión k=2.

## Resultados

Comando: `./erdos850 N` (misma fuente `erdos850.c`, `gcc -O2 -march=native`).

| N | firmas (N-2) | hashes distintos | clases hash duplicadas | n en clases duplicadas | colisiones exactas | wall | RSS pico |
|---|---|---|---|---|---|---|---|
| 100 000 000 | 99 999 998 | 98 845 106 | 1 145 993 | 2 300 885 | 0 | 25 s | 0.78 GB |
| 200 000 000 | 199 999 998 | 195 417 410 | 4 511 995 | 9 094 583 | 0 | 1:38 | 1.56 GB |
| 300 000 000 | 299 999 998 | 289 766 421 | 9 997 827 | 20 231 404 | 0 | 3:08 | 2.35 GB |
| 400 000 000 | 399 999 998 | 381 941 077 | 17 507 696 | 35 566 617 | 0 | 4:47 | 3.13 GB |

En todos los casos `exact_collisions=0`: ninguna clase de hash duplicada
contiene dos firmas exactamente iguales. Por tanto todas las firmas del
rango son distintas (N-2 firmas distintas).

El número de clases duplicadas crece como N^2/2^33, lo esperado para un
hash de 32 bits sobre datos genéricos: el hash se comporta como se espera
y el filtro exacto las examina todas.

## Obstáculo

- Computacional: coste O(N) en memoria (8N bytes) y O(N log log N +
  N log N) en tiempo; N = 4·10^8 usa ~3.1 GB y ~5 min. Subir más es
  cuestión de recursos, no de algoritmo.
- Lógico: no se conoce cota finita para una solución hipotética, así que
  ningún N finito cierra el problema. [ABIERTO]
- Bajo ABC fuerte se sabe que no hay solución (Shorey–Tijdeman).
  [LITERATURA]

## Salida clave (N = 4·10^8, run_4e8.log)

    N=400000000
    sieve_spotcheck_mismatches=0/1000
    signatures=399999998 distinct_hash=381941077 duplicated_hash_values=17507696 n_in_duplicated_hash_classes=35566617
    exact_collisions=0
    elapsed_sieve=14.70s elapsed_search=271.90s

(`time -v`: Elapsed 4:46.94, Maximum resident set size 3 126 988 kB.)
