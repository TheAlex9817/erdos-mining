# Erdős #813: h(18) y el caso K4-libre

Fecha: 2026-12-22. Directorio de trabajo: `erdos/813/`.

## Afirmación

**No existe ningún grafo K4-libre en 18 vértices en el que todo conjunto de 7
vértices contenga un triángulo.** Luego **h(18) ≥ 4** (en particular h(18) ≠ 3).
[PROBADO]

Como los subgrafos inducidos conservan la propiedad P y no aumentan el número
de clique, el testigo K4-libre de 12 vértices (`b7.txt`) da **h(n) = 3 para
7 ≤ n ≤ 12** [PROBADO], y h es no decreciente. El valor exacto de h(18) sigue
sin decidir: h(18) ≥ 4 y no se sabe si existe un testigo K5-libre (ω = 4).
[ABIERTO]

## Prueba de h(18) ≥ 4 (reducción a un único cálculo finito)

Sea G un grafo en 18 vértices con la propiedad P: todo 7-conjunto contiene un
triángulo.

**Lema 1 (a mano).** Si G es K4-libre, entonces Δ(G) ≤ 6.
*Prueba.* N(v) no puede contener un triángulo (sería un K4 con v). Si
|N(v)| ≥ 7, siete vértices cualesquiera de N(v) forman un 7-conjunto sin
triángulo, contradicción. ∎

**Lema 2 (computado, exacto).** Si F es K4-libre y todo 6-conjunto de F
contiene un triángulo, entonces |V(F)| ≤ 9. Además 9 se alcanza (B6 = 9).
*Prueba.* Búsqueda exhaustiva propia: en 10 vértices no hay ninguna solución
(2 244 284 nodos, 5 s). Por monotonía (todo subgrafo inducido de un testigo es
testigo), tampoco hay en n ≥ 10. Independientemente, z3 da `unsat` para n = 10
(36 s) y `sat` para n = 9. ∎

**Lema 3 (a mano).** En G, para todo vértice v, M = V \ ({v} ∪ N(v)) cumple la
hipótesis del Lema 2: todo 6-conjunto T ⊆ M da un 7-conjunto T ∪ {v}, y como v
no tiene vecinos en T, el triángulo de T ∪ {v} está dentro de T. G[M] es
K4-libre por ser subgrafo inducido. Luego |M| ≤ 9. ∎

**Conclusión.** |M| = 17 − d(v) ≤ 9 obliga a d(v) ≥ 8 para todo v, en
contradicción con Δ(G) ≤ 6. Por tanto no existe tal G. ∎

## Certificado y validación

Programas (en `erdos/813/`):
- `search813.c` — buscador exacto propio: backtracking vértice a vértice (cada
  vértice i elige X = N(i) ∩ {0..i−1}), propagación de restricciones (todo
  (k−1)-conjunto libre de triángulos del prefijo debe tener una arista dentro
  de X), poda tipo Ramsey (Δ ≤ k−1; X libre de triángulos), ruptura de simetría
  opcional (N(0) = {1..Δ}) y contadores por nivel.
- `brute.c` — verificador independiente: enumera TODOS los grafos en n
  vértices y comprueba K4-libre + propiedad P.
- `z3_gen.py` — codificación SMT independiente (z3, sin cota de grado).
- `verify813.py` — verificador independiente de testigos concretos.

Validación cruzada (search contra brute, coinciden exactamente):

| n | k | brute | search |
|---|---|-------|--------|
| 6 | 5 | 2320 | 2320 |
| 7 | 5 | 360 | 360 |
| 7 | 6 | 427822 | 427822 |

B6 = 9 (salidas en `b6.txt`, `B6_z3_n9.txt`, `B6_z3_n10.txt`, `b6sym.txt`):
- `./search813 9 6 5 0 1` → `SOL 1: ...` (existe en 9)
- `./search813 10 6 5 0` → `DONE ... nodes=2244284 sols=0 time=5.11s`
- `for D in 0 1 2 3 4 5; do ./search813 10 6 $D 1 1; done` → 0 soluciones con cada cota de grado
- `python3 z3_gen.py 10 4 6 600000` → `result unsat time 36.34`

Control del enunciado formal: `./search813 7 7 6 0 1` encuentra testigo en 7
vértices (p. ej. `SOL 1: 4-5 4-6 5-6`), coherente con `h 7 = 3`
(FormalConjectures/ErdosProblems/813.lean).

Búsqueda directa en 18 vértices (sin el argumento B6), `sym=1`, exhaustiva para
cada Δ (`r18_all.txt`): el árbol se agota con 0 soluciones para Δ = 0..5 (el
último nivel con X válidos es 6, 6, 9, 9, 10 y 12 respectivamente); Δ = 6 es la
más costosa y se ejecuta aparte.

## Cómo re-ejecutar

    cd erdos/813
    sh run_all.sh

o a mano:

    gcc -O2 -o search813 search813.c
    ./search813 10 6 5 0        # 0 soluciones: B6 <= 9
    python3 z3_gen.py 10 4 6    # unsat (comprobación independiente)

## Qué NO se ha probado

- **h(18) = 4**: no se ha decidido si existe un testigo K5-libre (ω = 4). La
  búsqueda local (recocido simulado) no encontró ninguno, pero no es
  exhaustiva. Solo está probado h(18) ≥ 4. [ABIERTO]
- n = 13..16 para K4-libre: la búsqueda directa agota el tiempo (existe testigo
  en 12; no se decide si existe en 13..16), así que no se afirma nada sobre
  h(13..16) salvo 3 ≤ h ≤ h(18).

## Etiquetas

- PROBADO: h(18) ≥ 4 (Lemas 1 y 3 a mano + Lema 2); h(n) = 3 para 7 ≤ n ≤ 12.
- EXACTO: B6 = 9 (búsqueda exhaustiva propia, validada contra fuerza bruta y
  contra z3).
- LITERATURA: problema Erdős #813; cotas conocidas n^{1/3} ≪ h(n) ≪ n^{1/2}
  (Erdős–Hajnal) y h(n) ≫ n^{5/12−o(1)} (Bucić–Sudakov); h(7) = 3
  (FormalConjectures).
- ABIERTO (aquí): h(18) = 4 (caso ω = 4) y por tanto el valor exacto de h(18).
