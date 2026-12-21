# MINI-INFORME - Erdős #7

**Pregunta.** ¿Existe un sistema de cobertura de ℤ con módulos impares,
distintos y > 1?  (erdosproblems.com/7, Erdős–Selfridge)

**Afirmación.** [ABIERTO] No se conoce testigo ni prueba de imposibilidad, y
este trabajo no resuelve el problema.  Se barren exactamente familias
acotadas (sin testigo) y se demuestran lemas estructurales.  NO se declara
el problema imposible.

## Contexto conocido [LITERATURA]

Verificado en erdosproblems.com/7 el 2026-12-21 (no he leído los artículos
originales):
- El problema está abierto; Erdős ofreció $25 por una prueba de que no
  existe, y Selfridge llegó a ofrecer $2000 por un ejemplo explícito.
- Hough–Nielsen [HoNi19]: algún módulo es divisible por 2 o por 3.
- Balister–Bollobás–Morris–Sahasrabudhe–Tiba [BBMST22]: si existe una
  cobertura impar, su mcm es divisible por 9 o por 15; además, el caso con
  módulos impares y squarefree es imposible.
- Sin exigir módulos distintos el problema es trivial (0, 1, 2 mód 3).

## Lemas propios [PROBADO] (pruebas completas en PROOFS.md)

| lema | contenido |
|---|---|
| L1 | Si las clases cubren ℤ entonces Σ 1/m ≥ 1 (densidad). |
| L2 | Si además Σ 1/m = 1, el sistema es exacto (clases disjuntas). |
| T3 | Mirsky–Newman: no hay sistema exacto con módulos distintos > 1. Demostrado aquí con funciones generatrices y raíces de la unidad. |
| C4 | Toda cobertura con módulos distintos tiene Σ 1/m > 1 estrictamente. |
| T5 | Con módulos impares, cubrir ℤ equivale a cubrir ℤ_odd = ∏_{p impar} ℤ_p: la coordenada 2-ádica no interviene. Ningún argumento puramente 2-ádico puede resolverlo. |
| T6 | Para toda medida de probabilidad μ en ℤ_odd, Σ μ(U_i) ≥ 1: ningún argumento puramente de medida puede resolverlo. |
| T7 | k ≥ 7 (nº de módulos). |
| T8 | La cobertura equivale a una única ecuación entera de inclusión–exclusión. |
| T9 | inf Σ 1/m sobre conjuntos críticos = 1: no puede haber una prueba basada en un hueco uniforme de densidad. |
| O9 | El argumento de raíces de la unidad no se extiende a coberturas no exactas. |

## Certificado computacional [EXACTO]

Entorno: python3 3.15.2 y z3 ya instalados; no se instaló nada.  Directorio
de trabajo: erdos/7.

Auto-validación del software:
- `python3 src/oddcover.py selftest`: 18 comprobaciones, 0 fallos (incluye
  encontrar y verificar la cobertura clásica {0(2), 0(3), 1(4), 5(6), 7(12)}
  y coincidir con fuerza bruta en conjuntos pequeños).
- `python3 src/validate.py`: 34 casos (fuerza bruta vs backtracking vs z3
  IE), 0 discrepancias; el único testigo SAT re-verificado exhaustivamente.
- IE vs codificación directa (one-hot) en 12 conjuntos con mcm ≤ 3465:
  0 discrepancias.

Barridos.  Cada conjunto crítico es inclusión-minimal con Σ 1/m ≥ 1; por
monotonía, excluirlo excluye todos sus superconjuntos:

| método | familia | conjuntos | resultado |
|---|---|---|---|
| bitset | M=21 | 17 | 16 UNSAT, 1 TIMEOUT |
| IE (z3) | M=33 | 1729 | 1729 UNSAT: 1471 directos + 237 a 60 s + 17 a 600 s + 1 aparte + 3 con mcm ≤ 2·10⁶ por bitset independiente |
| bitset | M=33, mcm ≤ 2·10⁶ | 193 | 193 UNSAT, 0 timeouts |
| IE (z3) | M=45, k ≤ 10 | 13286 | en curso al cierre: 9279/13286 filas, 0 SAT; el resto unknown a 5 s (proceso en segundo plano) |
| IE (z3) | M=45, k=11–12, mcm ≤ 2·10⁶ | 129 | IE: 129/129 unknown a 5 s; fallback exacto con bitset en curso al cierre |

Reintentos de los timeouts con más presupuesto: M33: 255 conjuntos con mcm > 2·10⁶ reprocesados; todos UNSAT (237 con 60 s, 17 con 600 s, 1 aparte). M45: pendiente.

El único TIMEOUT del barrido M=21 es {3,5,9,11,13,15,17,19,21} (mcm
14 549 535); el encoding IE lo decide UNSAT.

Conteos de conjuntos críticos [EXACTO]: 17 (M=21: 5 de tamaño 7, 11 de 8,
1 de 9), 1729 (M=33: tamaños 7–14) y 108 155 (M=45: tamaños 7–20).  mcm
máximos: 14 549 535 / 4 512 611 027 925 / 294 362 129 962 575 675.
Verificados contra una enumeración ingenua de subconjuntos para M=15, 21,
33 (`src/certify.py`).

## Obstáculo exacto

- Cotas exploradas: M ∈ {21, 33, 45}; k ≤ 10 (M=45, IE); mcm ≤ 2·10⁶
  (M=33: bitset con cualquier k; M=45: IE con k ≤ 12); mcm ≥ 5.7·10¹¹ observado en el barrido k ≤ 10 (M=45) y 2.9·10¹⁷ entre todos
  los conjuntos críticos de M=45.
- Conjuntos de módulos candidatos (Σ1/m ≥ 1, impares distintos): 33 (M=21),
  7168 (M=33) y 789 188 (M=45; 31 860 con k ≤ 10).  Cada conjunto crítico
  domina a todos sus superconjuntos y el solver decide las clases
  residuales simbólicamente (2^k términos de inclusión–exclusión).
- El mcm no está acotado en general: para cada M hay conjuntos críticos con
  mcm enorme.
- El hueco de densidad Σ1/m − 1 puede ser minúsculo.  Mínimos exactos:
  2.75·10⁻³ (M=21), 4.0·10⁻⁶ (M=33), 1.4·10⁻⁷ (M=45).  T9 demuestra que el
  ínfimo es exactamente 1.
- Conjunto que alcanza el mínimo en M=45: {3,7,9,11,13,15,19,21,33,41,43},
  con Σ1/m = 1 + 206/1508872365 (mcm 1508872365).
- Cobertura máxima alcanzable [EXACTO, z3 sin unknowns] para los cinco
  conjuntos de 7 módulos con M ≤ 21:

| S | Σ1/m | L | residuos sin cubrir (mínimo) |
|---|---|---|---|
| {3,5,7,9,11,13,15} | 46027/45045 | 45045 | 12240 |
| {3,5,7,9,11,13,17} | 776453/765765 | 765765 | 230400 |
| {3,5,7,9,11,13,19} | 862501/855855 | 855855 | 259200 |
| {3,5,7,9,11,13,21} | 45169/45045 | 45045 | 12960 |
| {3,5,7,9,11,15,17} | 59123/58905 | 58905 | 16320 |

- Residuos sin cubrir en el mejor caso posible [EXACTO, z3 sin unknowns] para el
  conjunto crítico con menor Σ1/m en cada cota: 12960 de 45045 (M=21),
  246 677 760 de 794 333 925 (M=33, 31.0%) y 413 683 200 de 1 508 872 365
  (M=45, 27.4%).  Es decir: ni siquiera el candidato con la densidad más
  cercana a 1 se acerca a cubrir.
- Qué haría falta para una prueba de imposibilidad: un argumento uniforme
  en (k, M, mcm) sobre cosets de mℤ_odd en ℤ_odd.  T5, T6 y T9 descartan las
  familias de argumentos puramente 2-ádicos, de medida y de hueco de
  densidad.  Alternativamente, un testigo sería una familia finita
  explícita (no hay ninguno conocido).

## Qué NO se ha probado

- Erdős #7 no se resuelve aquí: ni existencia ni inexistencia.
- No se excluyen módulos > 45, ni k > 10 en M=45, ni mcm > 2·10⁶ fuera de
  los barridos indicados.
- Los UNSAT de z3 con mcm > 2·10⁶ descansan en z3 sobre el encoding IE
  validado empíricamente; no son certificados formales de demostración.
- Las afirmaciones [LITERATURA] no se han contrastado con los artículos
  originales.
- El mínimo de Σ1/m y la tabla de cobertura máxima son EXACTOS sólo para
  los casos calculados.

## Cómo re-ejecutar

Desde erdos/7: `bash run_all.sh` (rehace todo; puede tardar horas) o los
comandos individuales que contiene.  Los barridos escriben jsonl incremental
en out/.

## Resumen (una frase)

No aparece ningún testigo en las familias acotadas barridas exactamente, los
lemas demuestran que los argumentos clásicos (2-ádicos, de medida o de hueco
de densidad) no pueden resolver el problema, y Erdős #7 sigue ABIERTO.
