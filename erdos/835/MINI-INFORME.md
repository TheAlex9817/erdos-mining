# MINI-INFORME - Erdős #835

**Pregunta.** ¿Existe k > 2 tal que los k-subconjuntos de {1,...,2k} se puedan
colorear con k+1 colores de modo que para todo A ⊂ {1,...,2k} con |A| = k+1
aparezcan los k+1 colores entre los k-subconjuntos de A?  Equivale a
∃k > 2 con χ(J(2k,k)) = k+1 (J = grafo de Johnson; dos k-subconjuntos son
adyacentes si se cortan en k−1 puntos).  erdosproblems.com/835.

**Afirmación.** [PROBADO para k ≤ 7]  Para k = 3,4,5,6,7 NO existe tal coloreo:
χ(J(2k,k)) > k+1.  Para k ≥ 8 no se decide aquí [ABIERTO].  Ningún k dio SAT,
así que no hay testigo que anuncie.

## Marco exacto [PROBADO] (src/01_bounds.py)

- Una clase de color en un coloreo propio de J(2k,k) es un conjunto de
  k-subconjuntos que se cortan en ≤ k−2 puntos, es decir, un empaquetamiento
  (k−1)-(2k,k,1).  Contando (k−1)-subconjuntos:  k·α ≤ C(2k,k−1).
- α = C(2k,k−1)/k si existe S(k−1,k,2k); si no, α ≤ C(2k,k−1)/k − 1.
- χ ≥ ⌈C(2k,k)/α⌉.

| k | v | C(v,k) | cota α = C(v,k−1)/k | S(k−1,k,2k) | α usado | χ ≥ | k+1 | decisión |
|---|---|---|---|---|---|---|---|---|
| 3 | 6 | 20 | 5 | no: λ₁ = 5/2 | 4 | 5 | 4 | NO por conteo |
| 4 | 8 | 70 | 14 | sí: AG(3,2) | 14 | 5 | 5 | NO por búsqueda exhaustiva |
| 5 | 10 | 252 | 42 | no: λ₂ = 28/3, λ₃ = 7/2 | 41 | 7 | 6 | NO por conteo |
| 6 | 12 | 924 | 132 | sí: W₁₂ | 132 | 7 | 7 | NO por búsqueda exhaustiva |
| 7 | 14 | 3432 | 429 | no: λ₁, λ₃, λ₅ no enteros | 428 | 9 | 8 | NO por conteo |

- k=3: 20 > 4·4.   k=5: 252 > 6·41 = 246.   k=7: 3432 > 8·428 = 3424.
- k=4 y k=6 quedan en el borde: χ ≥ k+1, hay que decidir si se alcanza.

## Decisiones

**k=3 [EXACTO].** DSATUR exhaustivo con 4 colores sobre J(6,3): no coloreable
(13 nodos; src/03_k3_k4.py).  Coincide con el conteo (α = 4).

**k=4 [EXACTO]** (src/03_k3_k4.py).
- α = 14 = |AG(3,2)| y 70 = 5·14: un 5-coloreo sería una partición de los 70
  4-subconjuntos de [8] en 5 copias de S(3,4,8) = AG(3,2) (cada clase de color,
  de tamaño máximo, es un S(3,4,8)).
- Se enumeran las 30 copias de AG(3,2) por exact cover (sin suponer unicidad) y
  se prueban las C(30,5) = 142506 selecciones: 0 particiones.
- Reducción estructural verificada en ambos sentidos: fijado un punto, los 7
  bloques por él de todo SQS(8) son {punto} ∪ (rectas de un plano de Fano)
  (30·8 casos), y todo Fano extiende a un SQS(8) con ese enlace (30 casos).
  Una partición en 5 SQS(8) daría un LS(2,3,7) = 5 planos de Fano que parten
  los 35 triples; probadas las C(30,5) selecciones: 0.

**k=6 [EXACTO, con la unicidad de W₁₂ como LITERATURA]**
(src/02_w12_all.py, src/04e_verify.py, src/04_ls512.py, src/04b_control.py).
- α = 132 = |W₁₂| y 924 = 7·132: un 7-coloreo sería una partición de los 924
  6-subconjuntos de [12] en 7 copias de W₁₂ = S(5,6,12).
- Todas las copias: una por exact cover y el resto como órbita bajo S₁₂,
  calculada como cierre bajo los generadores (trasposición (0 1) y 12-ciclo),
  cierre verificado exhaustivamente → 5040 copias (= 12!/95040, [LITERATURA]:
  S(5,6,12) es único salvo isomorfismo [Witt]).
- Perfil de intersección con una copia fija: 144 copias disjuntas, 2574 con 12
  bloques comunes, 1760 con 24, 495 con 36, 66 con 60.
- Entre las 144 copias disjuntas de una fija, NINGÚN par es disjunto: no hay 3
  copias de W₁₂ disjuntas dos a dos (comprobado también en representación de
  conjuntos planos, src/04e_verify.py).  Luego no hay 7 y no hay 7-coloreo.
- Búsqueda exact cover completa del 7-coloreo: 253 nodos, sin solución.
- Control del motor: máximo exacto de copias disjuntas = 2, ejemplo [0, 796].

**k=7 [PROBADO].** 3432 > 8·428 = 3424 (src/01_bounds.py).

**k ≥ 8 [ABIERTO].**  No decidido aquí.  La cota de conteo vale exactamente
k+1 cuando S(k−1,k,2k) existe, así que el problema se reduce a si existe un
large set LS(k−1,k,2k).  Para k=8 las condiciones de divisibilidad de
S(7,8,16) se cumplen; ni la existencia del diseño ni la del large set se
deciden en este trabajo.

## Qué NO se ha probado

- No se decide k ≥ 8: #835 no queda resuelto globalmente (sólo k ≤ 7).
- La completitud de la lista de copias de W₁₂ usa la unicidad de S(5,6,12)
  [LITERATURA]; el enumerador C++ independiente (src/w12_enum.cpp, completo
  por construcción pero lento) no llegó a terminar en el tiempo disponible.
- No hay certificados formales (Lean); las decisiones son búsquedas
  exhaustivas reproducibles sobre estructuras exactas.

## Cómo re-ejecutar

Desde erdos/835:  `bash run_all.sh`  (≈13 s: bounds, k=3/k=4, W₁₂,
verificación, control y búsqueda k=6; escribe out/*.log).  Comandos sueltos:
`python3 src/01_bounds.py`, `python3 src/03_k3_k4.py`,
`python3 src/02_w12_all.py`, `python3 src/04e_verify.py`,
`python3 src/04b_control.py`, `python3 src/04_ls512.py 2000000`.

## Resumen (una frase)

Para k = 3,4,5,6,7 no existe el coloreo (k=3,5,7 por cota de empaquetamiento;
k=4 y k=6 por búsqueda exhaustiva: no hay partición de los bloques en copias
del sistema de Steiner maximal), y k ≥ 8 queda abierto.
