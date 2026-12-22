# MINI-INFORME - Erdős #699

**Pregunta.** Para `1 ≤ i < j ≤ n/2`, ¿existe siempre un primo `p ≥ i` con
`p | gcd(C(n,i), C(n,j))`?  (erdosproblems.com/699, Erdős–Szekeres [ErSz78];
texto de la página en `survey/pages/699.txt`.)

**Afirmación.** [ABIERTO en general] Bajo la cota (B) `n ≤ j²`, el barrido es
exhaustivo para `j ≤ 1000` y no encuentra ningún contraejemplo [EXACTO].  No se
resuelve el problema general.

## 0. Dominio: `j ≤ n/2` es esencial [EXACTO]

Con el enunciado literal `1 ≤ i < j ≤ n` la afirmación es FALSA:
`gcd(C(4,1), C(4,4)) = 1` en `(n,i,j) = (4,1,4)` y
`gcd(C(10,6), C(10,7)) = 30 = 2·3·5` en `(10,6,7)` (todos los primos `< 6`).
Lo comprueba `src/verify699.py` (V3).  Todo el trabajo usa el enunciado de la
página, `j ≤ n/2`.

## 1. Contexto [LITERATURA]

- La página da el problema como abierto.  Erdős y Szekeres conjeturaron que
  `p ≥ i` puede mejorarse a `p > i` salvo casos especiales; para esa mejora el
  único contraejemplo conocido con `i ≥ 4` es
  `gcd(C(28,5), C(28,14)) = 2³·3³·5` (Guy B31).
- (B) `n ≤ j²` para todo contraejemplo: `survey/INFORME.md` la cita como
  probada; su prueba está en comentarios de la página que no tengo.  Ver §3.
- (EEES78) Ecklund–Eggleton–Erdős–Selfridge: `V > C(n,i)^{1/2}` salvo finitas
  excepciones explícitas, donde `V` es la parte de `C(n,i)` soportada en
  primos `≥ i` (no he podido consultar las excepciones).

## 2. Lemas propios [PROBADO]

| lema | enunciado | prueba |
|---|---|---|
| Z | `i = 1` nunca es contraejemplo | con `d = gcd(n,j)`, `n/d | gcd(n, C(n,j))` y `n/d ≥ n/j ≥ 2` |
| P | `p` primo, `n-i < p ≤ n` ⇒ `p | gcd(C(n,i),C(n,j))` | `p > n-i ≥ n/2 ≥ j > i`; Kummer/Legendre: `v_p` de ambos vale `floor(n/p) ≥ 1` |
| S | `p > j` primo ⇒ `p | C(n,i)` syss `n mod p < i` | `v_p(C(n,i)) = floor(n/p) - floor((n-i)/p)` (los términos `p²` se anulan) |
| I | si `lpf(n-r) > j` con `r < i` ⇒ `i` y todo `i' > i` no son contraejemplo | `p = lpf(n-r) > j` y `n mod p = r < i` |

Consecuencias: (P) en un contraejemplo `i ≤ n - prevprime(n)`; (S) con `i ≥ 2`,
`n(n-1)` no tiene primos `> j` (n y n-1 son j-suaves); (I) corta el bucle en `i`.

**Decisión exacta sin factorizar.** `g = gcd(C(n,i), C(n,j))` es
contraejemplo syss todos sus primos son `< i`.  Quitando de `g`, por división
exacta, todos los primos `p < i`, el resto es `1` syss contraejemplo: si es
`> 1`, todos sus primos son `≥ i` y dividen `g`.  Esto decide el predicado
EXACTAMENTE para cada triple; solo un contraejemplo exige factorización
completa (y sus primos son pequeños).

## 3. Cota `n ≤ j²` [LITERATURA / CONDICIONAL]

Re-derivación propia (CONDICIONAL porque usa EEES78):

- `V :=` parte de `C(n,i)` soportada en primos `≥ i`.
- (a) `V | C(j,i)` [PROBADO]: de `C(n,i)C(n-i,j-i) = C(n,j)C(j,i)` y `gcd(V,C(n,j)) = 1`.
- (b) `V > C(n,i)^{1/2}` [LITERATURA, EEES78 salvo excepciones].
- (c) `C(j²+1,i) > C(j,i)²` para `1 ≤ i ≤ j` [PROBADO: cada factor
  `(j²+1-k)/(j-k)² = 1 + (1+k(2j-1-k))/(j-k)² > 1`, y `i! ≥ 1`; comprobado
  exacto hasta `j = 1000`].

Si `n ≥ j²+1`, como `i ≤ n/2`: `C(n,i) ≥ C(j²+1,i) > C(j,i)² ≥ V² > C(n,i)`,
contradicción.  Luego `n ≤ j²` [CONDICIONAL en EEES78; LITERATURA según la
página].  `src/check_bound.py` comprueba (c) exactamente para `j ≤ 1000`.

## 4. Barrido exacto [EXACTO]

Comando principal (desde la raíz del repo):

    python3 erdos/699/src/search699.py --J 1000 --rows > erdos/699/out/sweep_J1000_ge.json

Dominio barrido: `2 ≤ i < j ≤ n/2`, `j ≤ J`, `n ≤ mult·j²`  (`i = 1`: lema Z).
`out/RESULTS.txt` resume todo; tabla principal:

| J | n_max | triples | gcd comprobados | podados P | podados S | podados I | contraejemplos | tiempo |
|---|---|---|---|---|---|---|---|---|
| 100 | 10⁴ | 24 174 150 | 65 272 | 5 938 024 | 18 026 504 | 144 350 | **0** | 0,13 s |
| 200 | 4·10⁴ | 393 363 300 | 520 287 | 89 733 645 | 301 570 024 | 1 539 344 | **0** | 1,19 s |
| 500 | 250 000 | 15 521 020 750 | 7 894 226 | 3 234 375 006 | 12 247 574 790 | 31 176 728 | **0** | 35,04 s |
| 1000 | 10⁶ | 249 167 416 500 | 61 313 735 | 48 893 687 761 | 199 915 269 225 | 297 145 779 | **0** | 507,74 s |

Robustez frente a la constante de (B): `--mult 2` y `--mult 3` (J = 100,
`n ≤ 2j²`, `n ≤ 3j²`) tampoco encuentran contraejemplos (80 517 y 90 066 gcd
comprobados).

## 5. Verificación adversarial [EXACTO]

`python3 src/verify699.py` (salida en `out/verify699.txt`), exit code 0:

| test | contenido | resultado |
|---|---|---|
| V1 | `decide()` vs factorización completa del gcd, 300 triples aleatorios × 2 variantes | 0 discrepancias |
| V2 | barrido con filtros vs fuerza bruta (J = 20, `ge` y `gt`) | listas idénticas |
| V3 | controles positivos: `(28,5,14)` (p>i, página) y dominio literal | encontrados; `g = 1080` |
| V4 | testigos explícitos `p ≥ i | g` en no-contraejemplos aleatorios | 50/50 verificados |
| V5 | certificado completo de cada contraejemplo del control `gt` | factorización + primalidad OK |
| V6 | auditoría exhaustiva con factorización completa, j ≤ 16 (14 400 triples) | ningún contraejemplo |

Contrastes adicionales a mayor escala (`out/cross_*.json`): con filtros vs sin
filtros S/I en J = 50 y J = 100, ambas variantes, mismas listas de
contraejemplos.  En la variante `p > i` el control encuentra exactamente
4 contraejemplos con `j ≤ 100`: `(10,3,5)` g=12, `(16,2,6)` g=8,
`(28,3,14)` g=36 y `(28,5,14)` g=1080 (el de la página).

## 6. Reproducir

    sh erdos/699/run_all.sh        # ~13 min, solo python3 (stdlib)

Genera de nuevo `out/verify699.txt`, `out/check_bound_1000.txt`,
`out/sweep_*.json`, `out/cross_*.json`, `out/RESULTS.txt` y `out/sha256.txt`.
Requisitos: python3 (probado con 3.15.2); no se instala nada.

## 7. Qué NO se ha probado [ABIERTO]

- La conjetura general para todo `j`: ABIERTO.
- Solo se barre `j ≤ 1000` (extender a J=2000 costaría ~2 h y ~300 MB).
- (B) no es incondicional en mi re-derivación: depende de EEES78, cuyas
  excepciones explícitas no he consultado.  El barrido se repitió con
  `n ≤ 2j²` y `3j²` (J = 100) por si la constante fuese otra.
- Obstáculo exacto para una prueba completa: haría falta (1) una cota
  explícita incondicional `n ≤ f(j)` y (2) un argumento uniforme en `j` para
  descartar los pares `(n,j)` que sobreviven a los filtros (con (S), `n` y
  `n-1` han de ser j-suaves con `n ≤ j²`; para cada `j` fijo Størmer lo
  decide, pero no hay uniformidad conocida en `j`).

## Resumen (una frase)

Bajo la cota publicada `n ≤ j²`, el barrido exhaustivo exacto hasta
`j ≤ 1000` (249 167 416 500 triples, 61 313 735 gcd comprobados) no encuentra
ningún contraejemplo de #699, con verificación adversarial en 6 frentes, sin
resolver el problema general.
