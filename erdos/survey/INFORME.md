# Minería de problemas de Erdős: residual finito y casos decididos exactamente

Fecha: 2026-12-22. Directorio de trabajo: `erdos/survey/`.

## Resumen ejecutivo

- Base revisada: `erdos/problems.yaml` — 1221 problemas, 569 abiertos
  (`informal_status.state == open`).
- La propia base clasifica 46 problemas no resueltos como `decidable` (8),
  `falsifiable` (29) o `verifiable` (9). Esa clasificación es exactamente el
  filtro de "residual finito o certificado finito" que pide esta tarea, así que
  se usó como punto de partida.
- Se descargaron los enunciados formales de `formal-conjectures`
  (`FormalConjectures/ErdosProblems`, 1109 ficheros Lean; se extrajeron 1100
  enunciados principales, 532 de ellos de problemas abiertos) y las páginas de
  erdosproblems.com de los 46 problemas clasificados.
- Se seleccionaron 10 candidatos y se ejecutó el que tiene el residual finito
  más limpio: **#475 para p = 17**, que queda **decidido por completo** con
  certificado exhaustivo (las 560 clases `A` de tamaño 13 admiten ordenación
  válida; comprobado por un verificador independiente).
- Además se barrió **#647** en `[25, 10^9]` sin encontrar testigo, y se intentó
  decidir **h(18)** del problema **#813** con z3 (sin resultado concluyente).

## 1. Método

1. `problems.yaml` -> `problems.json` (yq) y recuento por estados y etiquetas.
2. Clonado superficial de `formal-conjectures` (solo el directorio
   `ErdosProblems`) y extracción automática del enunciado principal de cada
   fichero `N.lean` (`survey/extract.py` -> `survey/statements.txt`).
3. Descarga de las páginas `erdosproblems.com/N` de los 46 clasificados
   (`survey/pages/`) y extracción del enunciado, notas y "recent developments"
   (`survey/short.txt`).
4. Priorización: solo cuentan los problemas con un **espacio de búsqueda
   finito a priori** o un **testigo finito** (grafo, sistema de cobertura,
   entero `n`, ordenación). Se descartan los que necesitan teoría nueva.
5. Ejecución exacta del mejor candidato, con verificador independiente.

Interpretamos las tres categorías de la base así: `decidable` significa que existe un
algoritmo de decisión finito; `falsifiable`/`verifiable` significan solo que el
contraejemplo o el testigo es un objeto finito comprobable, no que la búsqueda
esté acotada a priori. Los candidatos `decidable` son por tanto los más
valiosos, y entre ellos #475 es el único con un rango finito explícito y
pequeño.

## 2. Candidatos (máximo 10)

| # | tipo | enunciado breve | residual finito concreto | coste | certificado |
|---|---|---|---|---|---|
| 475 | decidable | ¿Todo `A ⊆ F_p*` se reordena con sumas parciales distintas? | para cada primo `p`: todos los `A` y todas las ordenaciones; el hueco abierto es `13 ≤ t ≤ p−4` (`t≤12` y `t≥p−3` ya están probados) | bajo: `p=17` 560 conjuntos, 55 s; `p=19` 12 444 conjuntos, minutos | tabla de ordenaciones válidas por `A`, verificada; o un `A` sin ordenación con búsqueda exhaustiva |
| 647 | verifiable | ¿Existe `n>24` con `max_{m<n}(m+τ(m)) ≤ n+2`? | búsqueda de `n`; cada `n` se comprueba con todos los `m<n` | bajo: 75 s hasta `10^9`; ~13 min hasta `10^10` | `n` explícito + factorización de todos los `m<n` relevantes |
| 813 | abierto | Estimar `h(n)` = mínimo número de clique tal que todo conjunto de 7 vértices contiene un triángulo | decidir `h(18)` es una instancia finita: ¿existe un grafo `K_4`-libre en 18 vértices con todo 7-conjunto triangular? | medio (SAT; z3 no terminó en 10 min) | grafo testigo de 18 vértices (SAT) o búsqueda exhaustiva documentada (UNSAT) |
| 23 | falsifiable | ¿Todo grafo libre de triángulos en `5n` vértices se hace bipartito borrando `≤ n^2` aristas? | `n=2`: todos los grafos libres de triángulos en 10 vértices | alto (enumeración de grafos + max-cut) | contraejemplo `G` con transversal de ciclos impares `>4`, o tabla exhaustiva para `n≤2` |
| 151 | falsifiable | ¿`τ(G) ≤ n − H(n)`? | para cada `n`, todos los grafos de `n` vértices y el valor `H(n)` (Ramsey inverso) | alto | contraejemplo `G` o tabla exhaustiva para `n` pequeño |
| 167 | falsifiable | Tuza: si `ν(G) = k` triángulos disjuntos, ¿basta borrar `2k` aristas? | para cada `k`, grafos con número de matching triangular `k` | alto | contraejemplo `G` con `ν` y `τ` exactos |
| 628 | falsifiable | ELT: grafo `k`-cromático sin `K_k` ⇒ ¿se parte en subgrafos `(a,b)`-cromáticos? | para cada `k`, grafos `k`-críticos | muy alto | contraejemplo `G` con `χ` y `ω` exactos |
| 699 | falsifiable | ¿Hay siempre un primo `p ≥ i` en `gcd(C(n,i), C(n,j))`? | para cada `j`, `n ≤ j^2` (cota probada) | medio | `(n,i,j)` contraejemplo + factorización exacta del gcd |
| 993 | falsifiable | ¿Es unimodal la sucesión de conjuntos independientes de todo árbol/bosque? | para cada `N`, todos los árboles y bosques de `≤ N` vértices | medio (generación de árboles + polinomio) | recuentos de árboles (A000055) + polinomios exactos, o un árbol contraejemplo |
| 1020 | decidable | Conjetura de matching de Erdős: `f(n;r,k) = max(...)` | para cada `(r,k)`, solo `n ∈ [kr, (r+1)k]` es no trivial | alto (valores extremales exactos de hipergrafos) | valores `ex` exactos para casos pequeños |

Excluidos tras inspección: **#7** (ya minado en `erdos/7`), **#701** y **#742**
(los docstrings Lean indican que ya están resueltos: Chang-Liu-Liu y Das-Fox;
la base no está actualizada), **#848** (gran `N` resuelto por Sawhney; el caso
pequeño no tiene umbral explícito en la página).

## 3. Ejecución exacta

### 3.1 #475, p = 17: caso decidido por completo [EXACTO]

Enunciado: para todo primo `p`, todo `A ⊆ F_p \ {0}` finito se puede reordenar
`A = {a_1,...,a_t}` de modo que las sumas parciales `a_1+...+a_m`
(`1 ≤ m ≤ t`) sean todas distintas en `F_p`.

Rango de la literatura (página de erdosproblems.com/475): probado para
`t ≤ 12` y para `p-3 ≤ t ≤ p-1` (todos los primos). Para `p = 17` el único caso
no cubierto es `t = 13`, con `C(16,13) = 560` conjuntos posibles.

- `survey/valid_order.cpp`: DFS exacto sobre todas las ordenaciones, con
  heurística de orden de candidatos; sin podas que descarten soluciones
  (una primera poda basada en "todo elemento restante debe tener su próxima suma libre" era INCORRECTA y se eliminó: comprobaba la suma actual, que cambia al añadir más elementos; el DFS final no usa ninguna poda que descarte soluciones).
- Resultado: `560/560` conjuntos con ordenación válida, `0` fallos,
  `0` desconocidos; el caso más duro exploró `17 861 440` nodos; tiempo total
  `55 s`.
- Certificado: `survey/cert17_t13.txt` (una ordenación explícita por cada
  `A`). Verificado de forma independiente por `survey/verify_order_cert.py`:
  cada ordenación es una permutación de `A`, sus 13 sumas parciales mód 17 son
  distintas, y los 560 conjuntos `A` son exactamente todos los 13-subconjuntos
  de `{1,...,16}` (completitud comprobada contra `itertools.combinations`).
- Auto-test adversarial del verificador: `cert17_bad.txt` (la misma tabla con
  una ordenación alterada) es RECHAZADO (`AssertionError` de suma repetida,
  exit 1), lo que descarta un verificador vacío.
- Conclusión: la identidad de #475 es cierta para `p = 17` (todos los `t`).

### 3.2 #475, p = 19: `t = 13` decidido; `t = 14, 15` en curso [EXACTO parcial]

Para `p = 19` el hueco es `t = 13, 14, 15` (`C(18,13)+C(18,14)+C(18,15) =
12 444` conjuntos). Para no recorrerlos uno a uno se usa la invariancia por
escala: si `(a_1,...,a_t)` es una ordenación válida de `A`, entonces
`(c a_1,...,c a_t)` lo es de `cA` para todo `c ∈ F_p*` (las sumas parciales se
multiplican por `c`, que es invertible). Basta por tanto un representante por
órbita de la acción de `F_p*`.

- `survey/valid_order2.cpp` (modo órbitas) con `survey/cert19_orbits.txt`.
- `t = 13`: **476 representantes**, `0` fallos, `0` desconocidos, peor caso
  `29 865 280` nodos. El número de órbitas coincide con la cuenta de Burnside
  (`C(18,13)/18`).
- Certificado verificado por `survey/verify_order_cert2.py`: cada ordenación
  es válida y los representantes son exactamente las 476 órbitas de los 8568
  conjuntos de tamaño 13 (órbitas recalculadas aparte con `itertools`).
- `t = 14` y `t = 15` quedan en ejecución al cierre: no se declara nada sobre
  ellos.

### 3.3 #647: barrido [25, 10^9] sin testigo [EXACTO]

`survey/search647.cpp` criba `τ(m)` por segmentos y mantiene
`M(m) = max_{m'≤m}(m' + τ(m'))`; el problema pide `n > 24` con
`M(n-1) ≤ n + 2`.

- Resultado: **no existe ningún `n ∈ [25, 10^9]`** con esa propiedad
  (`survey/search647_1e9.txt`; 75 s). El propio `n=24` es testigo
  (`M(23) = 26 = 24+2`), lo que valida el programa.
- Se lanzó una extensión a `10^10`, pero se detuvo para dar prioridad a #475;
  no hay resultado para ese rango. El barrido continuo no decide el problema
  (solo descarta un rango).

### 3.4 #813, h(18): intento SAT sin resultado [OBSTÁCULO]

`h(n)` = mínimo número de clique de un grafo en `n` vértices en el que todo
conjunto de 7 vértices contiene un triángulo. Decidir `h(18)` equivale a
decidir si existe un grafo `K_4`-libre en 18 vértices con la propiedad
(entonces `h(18)=3`, que es el mínimo posible) o no (`h(18) ≥ 4`).

- `survey/decide813.py`: codificación exacta en z3 (153 variables de arista,
  cláusulas de `K_4`-prohibido y una cláusula por cada 7-conjunto con sus 35
  triángulos). z3 devolvió `unknown` tras 600 s.
- Obstáculo exacto: ni testigo (para SAT) ni certificado de demostración
  (para UNSAT). No hay en el entorno ningún solver SAT que emita pruebas DRAT
  verificables, y z3 no da un certificado de insatisfacibilidad reutilizable.

## 4. Obstáculos exactos

- **#813 (h(18))**: z3 devuelve `unknown` a los 600 s incluso con la instancia
  pequeña (153 variables). Un SAT daría un testigo de 18 vértices trivialmente
  verificable, pero no se encontró; un UNSAT necesitaría una prueba
  formalizable (DRAT/verificador propio), que el entorno no ofrece. No se
  declara nada sobre `h(18)`.
- **#475 (p=19)**: `t = 13` decidido con certificado; `t = 14, 15` pendientes.
  Si algún conjunto agota el tope de nodos, se reportará como `unknown`, no
  como fallo.
- **#647**: la búsqueda no está acotada a priori; ningún barrido decide el
  problema, solo descarta rangos.
- **#23, #151, #167, #628, #699, #993, #1020**: residual finito pero espacio
  enorme o no acotado a priori; se estiman en la tabla §2 y no se ejecutan aquí.

## 5. Reproducir

```sh
cd erdos
python3 survey/extract.py      # enunciados Lean -> survey/statements.txt
python3 survey/compact.py      # resumen legible -> survey/compact.txt

# #475 p=17 (decisión completa)
g++ -O2 -o survey/valid_order survey/valid_order.cpp
./survey/valid_order 17 13 13 1000000000 > survey/cert17_t13.txt   # ~55 s
python3 survey/verify_order_cert.py 17 13 survey/cert17_t13.txt

# #475 p=19 (modo orbitas; t=13 completo, t=14,15 en curso)
g++ -O2 -o survey/valid_order2 survey/valid_order2.cpp
./survey/valid_order2 19 13 15 1000000000 1 > survey/cert19_orbits.txt
python3 survey/verify_order_cert2.py 19 13 survey/cert19_orbits.txt 1

# #647 (criba de tau, sin testigo hasta 10^9)
g++ -O2 -march=native -o survey/search647 survey/search647.cpp
./survey/search647 1000000000        # ~75 s

# #813 h(18) (z3, devuelve unknown)
python3 survey/decide813.py 18 4 600000
```

## 6. Ficheros

- `INFORME.md` - este informe.
- `valid_order.cpp`, `valid_order` - buscador exacto de ordenaciones (#475).
- `cert17_t13.txt` - certificado de #475, `p=17`, `t=13` (560 ordenaciones).
- `verify_order_cert.py` - verificador independiente del certificado.
- `cert19.txt` - barrido directo de #475 en `p=19`, abortado al pasar a la
  versión por órbitas.
- `valid_order2.cpp`, `cert19_orbits.txt`, `verify_order_cert2.py` - versión
  por órbitas de #475 (`p=19`), su certificado y su verificador.
- `search647.cpp`, `search647` - criba segmentada de `tau` para #647.
- `search647_1e9.txt` - salida del barrido a `10^9`.
- `search647_1e10.txt` - intento de extensión a `10^10`, detenido sin
  resultado.
- `decide813.py` - codificación z3 de la decisión `h(18)` (#813).
- `extract.py`, `compact.py`, `statements.txt`, `compact.txt` - extracción
  de enunciados Lean.
- `pages/`, `short.txt` - páginas de erdosproblems.com y su texto.
- `fc/` - clon superficial de formal-conjectures (solo `ErdosProblems`).

## 7. Resumen (una frase)

Se filtraron 46 problemas con residual finito de una base de 1221, y se decidió
por completo el caso `p = 17` de #475 con un certificado exhaustivo de 560
ordenaciones válidas verificado de forma independiente, sin encontrar testigo
en #647 hasta `10^9` y sin poder decidir `h(18)` (#813) con z3.
