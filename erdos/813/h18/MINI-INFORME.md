# Erdős #813 · h(18) · MINI-INFORME

Fecha: 2026-12-22. Directorio: `erdos/813/h18/`.

h(n) = mínimo número de clique forzado en un grafo de n vértices en el que
**todo 7-conjunto contiene un triángulo** (propiedad P).

## Afirmaciones

- **h(18) ≥ 4** [PROBADO, previo]: no hay grafo K4-libre en 18 con P
  (prueba y certificado en `../INFORME813.md`: B6 = 9 exhaustivo + lemas).
- **h(18) ≤ 5** [PROBADO aquí]: el testigo `E18K6` (18 vértices, 98 aristas)
  tiene P, contiene K5 y no K6. Construcción: testigo de 17 (α = 3) + vértice
  universal (α ≤ 4 ⇒ todo 6-conjunto tiene arista ⇒ todo 7-conjunto que
  contiene el universal tiene triángulo).
- **h(18) ∈ {4,5}** [PROBADO]. Y **h(18) = 4 syss existe testigo K5-libre en
  18**; si no existe, h(18) = 5. El caso K5-libre-18 es el único abierto.
- **Lema α ≤ 4** [PROBADO a mano]: si G tiene n ≥ 10 vértices, P, y ω(G) ≤ 4,
  entonces α(G) ≤ 4.

## Prueba del lema α ≤ 4

Sea A independiente con |A| = 5. Para x, y ∉ A, el 7-conjunto A ∪ {x,y} debe
contener un triángulo T. Como A es independiente, T no puede tener 2 vértices
de A; si tiene 1, T = {a,x,y} exige la arista xy; si tiene 0, T ⊆ {x,y} es
imposible. Luego todo par fuera de A es adyacente: V\A es un clique de tamaño
n − 5 ≥ 5 > 4 ≥ ω(G). Contradicción. ∎

Consecuencia (poda exacta α ≤ 4 en la búsqueda): un 5-conjunto independiente
en un prefijo nunca podrá completarse a un testigo con ω ≤ 4.

## Ficheros

- `WITNESSES.txt`    – E17 (testigo K5-libre de 17) y E18K6 (testigo K6-libre de 18).
- `verify_h18.py`    – verificador independiente exacto (aritmética entera) + controles adversariales.
- `verify_any.py`, `verify_sol.py` – utilidades de verificación de salidas del buscador.
- `search_extend.js` – probador de extensión exacto (node) con poda α ≤ 4.
- `search813_k.c`    – buscador exhaustivo en C (adaptación de `../search813.c`).
- `b5.sh`            – cálculo de B5 (máx. n de un K5-libre con todo 6-conjunto triangular).
- `logs/`            – salidas de verificación y de búsqueda.

## Cómo re-ejecutar

```sh
cd erdos/813/h18
python3 verify_h18.py                       # verificación + controles adversariales
node search_extend.js                       # no-extensión de E17 a 18 (exhaustiva)
gcc -O2 -march=native -o search813_k search813_k.c
# exhaustivo K5-libre en n=18, un proceso por Delta (usar los 16 núcleos):
for d in $(seq 0 16); do ./search813_k 18 7 5 $d 1 1 0 1 > logs/k5_n18_d$d.log; done
```

## Verificación independiente (salida clave)

`python3 verify_h18.py` → `logs/verify.log`:

- E17   {'n': 17, 'edges': 81, 'bad7': 0, 'K5': False, 'K6': False, 'alpha': 3}
- E18K6 {'n': 18, 'edges': 98, 'bad7': 0, 'K5': True,  'K6': False, 'alpha': 3}
- Controles corruptos (todos RECHAZADOS):
  quitar arista → 1/25/48 sietes malos; añadir arista → aparece K5;
  C17 basura → 19448 sietes malos.
- `ALL CHECKS PASSED`.

`node search_extend.js` → `logs/extend_E17.log`: 289 6-conjuntos sin triángulo;
enumeración exhaustiva de X (1283 nodos): **0 X válidos** ⇒ E17 no extiende a 18.

## Buscador exhaustivo (C) y su validación

`search813_k n k klim capd sym maxsol tlimit alphap`:
construye vértice a vértice con X = N(i) ∩ {0..i−1}, exige X K_{klim−1}-libre
(comprobación incremental: X∩N(u) K_{klim−2}-libre), que X golpee todo
(k−1)-conjunto sin triángulo, poda α ≤ 4 (si n ≥ klim+5) y ruptura de
simetría (vértice 0 de grado Δ con N(0) = {1..Δ}).

Validación:
- Coincidencia EXACTA con el `../search813` original en la ruta K4:
  n=10,k=6,capd=5 → `level 9: dfs=120960 Xvalid=0` (idéntico);
  n=7,k=5,capd=4 → `level 6: dfs=2320 Xvalid=360` (idéntico).
- Los testigos K5-libres que produce la ruta K5 se verifican con
  `verify_h18.py` (p. ej. n=10: 15 aristas, 0 sietes malos, sin K5).
- Bug encontrado y corregido durante la validación: la comprobación
  incremental de X era K_{klim−1}-libre en vez de K_{klim−2}-libre
  (un testigo de 13 con un K5 lo delató; la verificación independiente
  lo confirmó). La versión final está validada contra `search813`.

## Búsqueda exhaustiva K5-libre en 18

Comando: `for d in $(seq 0 16); do ./search813_k 18 7 5 $d 1 1 0 1 > logs/k5_n18_d$d.log; done`

Estado: EN CURSO (segundo plano, 8 procesos en paralelo, límite 6 h por Delta;
reanudable con el mismo comando). Sin testigo encontrado hasta el cierre de esta sesión;
los logs `logs/k5_n18_d*.log` quedan vacíos hasta que un proceso termina o encuentra SOL.

Diagnóstico (Δ=12, límite 2 s; `logs/diag_2s_d12.txt`): 51200 nodos en 2 s; el árbol se
concentra en los niveles 9-11 (nivel 9: 855 dfs / 23435 X válidos; nivel 10: 23427 / 26183;
nivel 11: 26183 / 684; nivel 12: 684 / 0 ramas que mueren). El volumen frente a los ~30M
nodos del caso K4-libre (Δ=5) de `../INFORME813.md` hace incierto que 6 h por Δ basten;
si algún Δ termina con `sols=0` para todo Δ se concluiría h(18)=5 (caso K5-libre UNSAT).

## Evidencia de no extensión por testigo (resumen)

- E17 (17 vértices, 81 aristas, Δ=12, α=3): no extiende (exhaustivo).
- ≥ 10 clases de testigos de 17 (invariantes: grados, α, nº triángulos, nº K4),
  todas α=3, Δ=12, 81–82 aristas: ninguna extiende (enumeración completa).

## Qué NO se ha probado

- h(18) = 4 ó 5 mientras no cierre la búsqueda exhaustiva (o se enumere todo
  testigo de 17). La evidencia apunta a que no hay testigo K5-libre en 18.
- M4 = máx. n de un K4-libre con P, y B5 (ver b5.sh).
- Comprobación web/OEIS de novedad: sin acceso a red desde este entorno.

## Etiquetas

- PROBADO: h(18) ≥ 4 (previo); h(18) ≤ 5; h(18) ∈ {4,5}; lema α ≤ 4.
- EXACTO: testigos E17 y E18K6 verificados; no-extensión de E17 y de las
  clases muestreadas; buscador C validado contra search813.
- LITERATURA: h(13..17) = 4 y UNSAT K4-libre en 13 (submission k9dzjz,
  citada por el planner; sin acceso web desde aquí).
- ABIERTO: h(18) = 4 vs 5 (caso K5-libre en 18).
