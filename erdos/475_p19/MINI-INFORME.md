# MINI-INFORME: Erdos #475, p = 19, t = 13, 14, 15

Fecha: 2026-12-22. Directorio de trabajo: `erdos/475_p19/` (sobre `erdos/survey/` solo lectura).

## Enunciado

Para todo primo p y todo A subconjunto de F_p \ {0}, A se reordena como
a_1,...,a_t de modo que las sumas parciales a_1+...+a_m (1 <= m <= t) sean
todas distintas en F_p.

Rango publicado (segun survey/INFORME.md, erdosproblems.com/475): cierto para
t <= 12 y para p-3 <= t <= p-1. Para p = 19 el hueco es t = 13, 14, 15.

## Metodo

Invariancia de escala: si (a_i) es valida para A, entonces (c*a_i) lo es para
c*A (c en F_19^*), porque las sumas parciales se multiplican por c. Basta
decidir un representante por orbita de F_19^* sobre los t-subconjuntos.

- Motor: `valid_order2` (copia de survey/valid_order2.cpp), modo orbitas.
  DFS completo sobre las ordenaciones; la unica poda descarta un elemento
  cuya siguiente suma parcial ya aparecio (es correcta: esa suma no cambia
  al anadir mas elementos). Tope de nodos: 5e9; ningun caso lo agoto
  (maximo observado 961 597 501).
- Verificador independiente: `verify_order_cert2.py` (copia de survey/).
  Comprueba A subconjunto de F_19^*, |A| = t, que ORD es permutacion de A,
  que las t sumas parciales son distintas, que no hay A repetido, y que los
  A del certificado son EXACTAMENTE las orbitas canonicas recalculadas con
  itertools a partir de todos los t-subconjuntos.
- Recuento de orbitas por Burnside (`burnside.py`), independiente del motor.

## Resultados

| t  | conjuntos | orbitas (Burnside) | reps OK | fails | unknown | maxnodes    | tiempo    |
|----|-----------|--------------------|---------|-------|---------|-------------|-----------|
| 13 | 8568      | 476                | 476     | 0     | 0       | 29 865 280  | (survey)  |
| 14 | 3060      | 172                | 172     | 0     | 0       | 170 767 241 | 3m32.7s   |
| 15 | 816       | 46                 | 46      | 0     | 0       | 961 597 501 | 3m17.8s   |

Burnside: t=13: 8568/18 = 476; t=14: (3060+36)/18 = 172; t=15: (816+6+6)/18 = 46.
El cociente ingenuo C(18,t)/18 solo coincide en t=13; en t=14 da 170 y en
t=15 da 45.33 porque hay conjuntos fijados por elementos de orden 2 o 3.

Certificados: `cert19_t14.txt` (172 lineas OK + resumen) y `cert19_t15.txt`
(46 lineas OK + resumen), ambos verificados. Las lineas OK coinciden una a una
con la seccion correspondiente de survey/cert19_orbits.txt (comprobado con
diff). No hubo ningun UNKNOWN: el tope de nodos no se agoto.

Test adversarial: `bad_sum.txt` (misma A, orden con suma repetida),
`bad_missing.txt` (falta un representante) y `bad_dup.txt` (representante
duplicado) son RECHAZADOS por el verificador con exit=1 (ver `LOG.txt`).

## Que queda decidido y que no

- p = 19, t = 13: PROBADO / EXACTO (ya estaba; reverificado aqui).
- p = 19, t = 14: PROBADO / EXACTO (172/172 orbitas con ordenacion valida).
- p = 19, t = 15: PROBADO / EXACTO (46/46 orbitas con ordenacion valida).
- p = 19, todo t: PROBADO (t <= 12 y t >= 16 por literatura; 13-15 aqui).
- Erdos #475 general (todo p): ABIERTO.

## Reproducir

    g++ -O2 -o valid_order2 valid_order2.cpp
    ./valid_order2 19 14 14 5000000000 1 > cert19_t14.txt
    ./valid_order2 19 15 15 5000000000 1 > cert19_t15.txt
    python3 verify_order_cert2.py 19 14 cert19_t14.txt 1
    python3 verify_order_cert2.py 19 15 cert19_t15.txt 1
    python3 burnside.py
    sh make_log.sh    # reconstruye LOG.txt
