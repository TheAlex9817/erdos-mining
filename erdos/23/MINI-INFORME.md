# Erdős #23, caso n = 2 (10 vértices): certificado exhaustivo

Fecha: 2026-12-22. Directorio: `erdos/23/`.
Etiquetas usadas: **[PROBADO]**, **[EXACTO]**, **[LITERATURA]**, **[ABIERTO]**,
**[ESTIMADO]**.

## 1. Enunciado exacto

Página (copiada en `erdos/survey/pages/23.txt`):

> Can every triangle-free graph on $5n$ vertices be made bipartite by deleting
> at most $n^2$ edges?

Formalización Lean (`erdos/survey/fc/FormalConjectures/ErdosProblems/23.lean`,
teorema `erdos_23`, marcado `research open`):

```lean
theorem erdos_23 :
    ∀ (n : ℕ) (V : Type) [Fintype V], Fintype.card V = 5 * n →
      ∀ (G : SimpleGraph V), G.CliqueFree 3 →
        ∃ (H : SimpleGraph V),
          H ≤ G ∧ H.IsBipartite ∧ (G.edgeFinset \ H.edgeFinset).card ≤ n^2
```

Equivalencia usada: para un grafo `G`, el mínimo número de aristas que hay que
borrar para hacerlo bipartito es `m − MaxCut(G)` con `m = |E(G)|`. En efecto,
todo subgrafo bipartito máximo se puede tomar como las aristas que cruzan un
corte (colorear una componente bipartita con 2 colores y añadir todas las
aristas de `G` que cruzan ese corte), así que `max |E(H)| = MaxCut(G)`.

Para `n = 2`: `5n = 10` vértices y umbral `n^2 = 4`.

## 2. Resultado principal para n = 2  [PROBADO computacionalmente, EXACTO]

Se enumeraron **todas** las clases de isomorfía de grafos libres de triángulos
en 10 vértices: **12172 grafos**.

Para cada uno se calculó el MaxCut exacto por fuerza bruta sobre los 512 cortes
(y el verificador sobre los 1024 subconjuntos). El máximo de
`bip(G) = m − MaxCut(G)` es:

```
S level 10 graphs 12172 maxbip 4
H 0:5479 1:5270 2:1397 3:25 4:1
```

- `max bip = 4 = n^2`: **no hay contraejemplo para n = 2**; la cota se alcanza
  (es exacta, no mejorable).
- El único extremal es `C5[2]` (blow-up equilibrado de `C5`, 20 aristas,
  `MaxCut = 16`, `bip = 4`), índice 12170 de la tabla:

```
G 12170 10 20 16 4 19b3cde1e0 : 0-4 0-5 0-6 0-7 1-4 1-5 1-6 1-7 2-6 2-7 2-8 2-9
3-6 3-7 3-8 3-9 4-8 4-9 5-8 5-9
```

- Certificado del extremal: los 512 cortes dan como máximo 16 (no se puede
  borrar solo 4 aristas y quedar bipartito), y el verificador comprueba además
  los `C(20,0)+C(20,1)+C(20,2)+C(20,3) = 1351` subconjuntos de ≤ 3 aristas: en
  ninguno el grafo resultante es bipartito; algún subconjunto de 4 sí lo es.

## 3. Certificado reproducible

Programas (todos en `erdos/23/`, C puro, sin dependencias):

- `tfg.c` — generación canónica propia y MaxCut exacto.
  - Exhaustiva por inducción: todo grafo libre de triángulos en `k+1` vértices
    se obtiene de uno en `k` vértices añadiendo un vértice cuyo entorno es un
    conjunto independiente; se prueban todos los conjuntos independientes de
    cada representante.
  - Forma canónica: refinamiento equitativo (grados y después recuento de
    vecinos por celda) + minimización exhaustiva de la cadena de adyacencia
    sobre todos los órdenes compatibles con las celdas. La clave es una matriz
    de adyacencia real, luego clave igual ⇔ isomorfos.
  - MaxCut por los `2^(n−1)` cortes (el vértice 0 se fija en un lado; el
    complemento de un corte tiene el mismo valor).
- `verify.c` — verificador independiente: reconstruye cada grafo desde su lista
  de aristas, comprueba que es simple y libre de triángulos, recalcula MaxCut
  sobre **todos** los `2^n` subconjuntos (método distinto), comprueba
  `m`, `MaxCut`, `bip ≤ 4`, claves distintas y las líneas resumen `S/H/E`;
  hace los certificados de borrado del extremal y los controles.
- `brute.c` — generación independiente para `n ≤ 7`: enumera **todos** los
  grafos etiquetados (subconjuntos de aristas) y canonicaliza con el mínimo
  sobre todas las permutaciones que respetan la multisecuencia de grados
  (método deliberadamente simple y separado del refinamiento).
- `blowup.c` — MaxCut exacto de todos los blow-ups completos de `C5` en `N`
  vértices (todas las composiciones).

Salidas clave (guardadas):

```
$ ./verify n10_table.txt        # exit 0
EXTREMAL idx 12170 m 20 maxcut 16 bip 4: no <=3-edge deletion is bipartite, some 4-edge deletion is
CONTROL C5: maxcut 4, bipartization 1 (exact)
CONTROL C5x2: maxcut 16, bipartization 4 (exact), isomorphic to extremal graph: yes
VERIFIED: 12172 graphs, all triangle-free, all maxcuts recomputed over all 2^10 subsets, max bipartization 4, keys distinct
```

## 4. Controles y validación cruzada

- **C5 (n = 1)** [EXACTO]: `MaxCut = 4`, `bip = 1 = n^2`. Cero borrados no lo
  hacen bipartito; uno sí. Coincide con el caso `n1` y `n1_tight` del fichero
  Lean (allí con prueba formal enlazada).
- **C5[2] (n = 2)**: `MaxCut = 16`, `bip = 4`; isomorfo al único extremal de la
  tabla (verificado por un test de isomorfismo por backtracking independiente).
- **Recuentos de clases** para `n = 1..11`:

```
1, 2, 3, 7, 14, 38, 107, 410, 1897, 12172, 105071
```

  - Para `n ≤ 7` coinciden con `brute.c` (generación independiente). [PROBADO]
  - Para `n ≤ 11` coinciden con la secuencia publicada A006785 de grafos libres
    de triángulos. [LITERATURA / comprobación de memoria] No hay acceso a red
    en esta máquina, así que no se pudo consultar OEIS en vivo; los valores se
    citan de memoria. La exhaustividad del caso `n = 10` no depende de OEIS:
    depende de la construcción inductiva y de la validación independiente.
- **n = 11** (extra, no necesario para n = 2): 105071 grafos, `max bip = 4`
  también, en 23 s.

## 5. n = 3 (15 vértices): coste y resultado parcial

**Caso completo: [ABIERTO]. No se ha decidido.** Decidirlo exige enumerar
todos los grafos libres de triángulos en 15 vértices (o un argumento nuevo).

Coste documentado:

- Recuentos medidos: `n=10: 12172`, `n=11: 105071` (factor ×8.63; los factores
  anteriores fueron ×6.4 y ×4.6 y crecen).
- El recuento exacto para `n = 15` (A006785(15)) no está disponible sin red.
  Extrapolando solo como estimación: `≥ 6·10^8` si el factor ×8.6 se mantuviera,
  y el orden realista es `10^9–10^10` clases. [ESTIMADO]
- Cada grafo necesita `2^14 = 16384` cortes para el MaxCut exacto, más la
  canonicalización: del orden de `10^13–10^14` evaluaciones de corte. Con los
  tiempos medidos (`1.6 s` para `n=10`, `23 s` para `n=11`), eso son semanas o
  años de CPU. No se intentó.

Resultado parcial exacto que sí se hizo [EXACTO]:

- Se enumeraron los **3876** blow-ups completos de `C5` en 15 vértices
  (todas las composiciones de 15 en 5 partes no negativas) y se calculó su
  MaxCut exacto sobre 16384 cortes cada uno:

```
blowup N 5  maxbip 1 attained by 1 composition(s), e.g. (1,1,1,1,1)
blowup N 10 maxbip 4 attained by 1 composition(s), e.g. (2,2,2,2,2)
blowup N 15 maxbip 9 attained by 1 composition(s), e.g. (3,3,3,3,3)
```

- Es decir, dentro de esa familia el máximo es exactamente `9 = n^2`, alcanzado
  solo por `C5[3] = (3,3,3,3,3)`. Esto **no** prueba el caso `n = 3` completo:
  solo lo prueba para los blow-ups de `C5`.

## 6. Qué NO se ha probado

- No se ha decidido el problema para `n ≥ 3`; el enunciado general sigue
  **[ABIERTO]**.
- Para `n = 2` sí se ha decidido: el máximo sobre las 12172 clases es 4, luego
  la respuesta es afirmativa y la cota es exacta. La exhaustividad se apoya en
  la construcción inductiva (demostrada exhaustiva por argumento), no en
  `geng`/nauty (no instalados).
- No se han buscado contraejemplos fuera de los casos enumerados.
- La estimación de coste para `n = 15` es una extrapolación, no una medida.
- No se ha formalizado nada en Lean; el certificado es computacional en C.

## 7. Cómo re-ejecutar

```sh
cd /home/alexis/Documentos/git/General/erdos/23

gcc -O2 -o tfg tfg.c
./tfg 10 > n10_table.txt          # 1.6 s; imprime recuentos, resumen y la tabla completa

gcc -O2 -o verify verify.c
./verify n10_table.txt           # exit 0 con el bloque VERIFIED

gcc -O2 -o brute brute.c
./brute                          # 1,2,3,7,14,38,107 para n=1..7

gcc -O2 -o blowup blowup.c
./blowup 15                      # maxbip 9, único (3,3,3,3,3)
```

Ficheros de datos: `n10_table.txt` (tabla certificada de las 12172 clases),
`n10_verify.txt`, `n11_counts.txt`, `n_blowup.txt`, `brute_counts.txt`.

## 8. Resumen en una frase

Para `n = 2` la conjetura de Erdős #23 es cierta y exacta: los 12172 grafos libres
de triángulos en 10 vértices tienen como máximo `4 = n^2` aristas que hay que
borrar para hacerlos bipartitos, con `C5[2]` como único extremal, mientras que el
caso `n = 3` (15 vértices) queda abierto salvo en la familia de blow-ups de `C5`,
donde el máximo exacto también es `9 = n^2`.
