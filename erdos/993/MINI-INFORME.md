# MINI-INFORME -- Erdos #993

Fecha: 2026-12-22. Directorio de trabajo: `erdos/993/`.

## 1. Afirmacion

Para todo arbol o bosque finito `T` (grafo aciclico, posiblemente disconexo),
sea `i_k(T)` el numero de conjuntos independientes de vertices de tamano `k`.
La afirmacion es que la sucesion `i_0, i_1, ..., i_alpha` es **unimodal** en
sentido no estricto: existe `m >= 0` con

    i_0 <= i_1 <= ... <= i_m >= i_{m+1} >= i_{m+2} >= ...

## 2. Enunciado exacto y fuentes

- `survey/pages/993.txt` (erdosproblems.com/993): "The independent set sequence
  of any tree or forest is unimodal." Es una pregunta de Alavi, Malde, Schwenk
  y Erdos [AMSE87], que probaron que es falsa para grafos generales (todo
  patron de desigualdades se alcanza). La version para conjuntos
  independientes de *aristas* la probo Schwenk [Sc81] para todo grafo.
- **No existe enunciado Lean de #993**: no hay `993.lean` en `survey/fc/`, la
  base `problems.yaml` dice `formalized: no` y la pagina dice "Formalised
  statement? No". El enunciado informal de la pagina es, por tanto, la
  referencia exacta.

## 3. Resultado de este trabajo

**PROBADO por calculo exhaustivo (no por demostracion general):** todo arbol
con 1..21 vertices y todo bosque con 1..21 vertices tienen el polinomio de
independencia unimodal. **0 contraejemplos.**

| n | arboles enraizados A000081 | arboles A000055 | bosques A005195 |
|--:|--:|--:|--:|
| 18 | 1 721 159 | 123 867 | 307 199 |
| 19 | 4 688 676 | 317 955 | 775 529 |
| 20 | 12 826 228 | 823 065 | 1 977 878 |
| 21 | 35 221 832 | 2 144 505 | 5 086 638 |

Acumulados hasta 21 vertices: **3 490 529** arboles y **8 355 831** bosques,
todos comprobados. Los recuentos coinciden termino a termino con OEIS
(A000081, A000055) y con el transformado de Euler de A000055 (A005195), que se
recalculan independientemente en `verify.py` con enteros exactos de Python.

## 4. Metodo (todo exacto, sin hashes ni punto flotante)

1. **Generacion canonica de arboles enraizados** (`trees_scan.cpp`): cada
   arbol enraizado es un multiconjunto de arboles enraizados menores; la
   recursion de multiconjuntos con indices no decrecientes genera cada
   multiconjunto exactamente una vez. Se procesa por tamanos.
2. **Polinomio de independencia** por DP en el arbol: con `A_v` = polinomio
   con la raiz excluida y `P_v` = polinomio total,
   `A_v = prod P_hijo`, `B_v = x * prod A_hijo`, `P_v = A_v + B_v`.
   Coeficientes enteros `uint32` (cota `2^n <= 2^21`, sin desbordamiento).
3. **Deduplicacion exacta de arboles libres**: todo arbol libre se puede
   enraizar en su centro. Se calcula la clave canonica AHU enraizada en el
   centro (o el par ordenado de mitades si el centro es una arista) y se
   comparan cadenas exactas al ordenar y deduplicar. No se usan hashes.
4. **Bosques**: multiconjuntos de arboles libres, cada uno exactamente una
   vez, multiplicando polinomios incrementalmente.

## 5. Certificado y controles adversariales

- `./trees_scan --selftest` imprime `SELFTEST OK`. Comprueba, para **cada**
  arbol enraizado de n <= 10: (a) el DP coincide con la enumeracion exhaustiva
  de subconjuntos independientes (2^n mascaras); (b) para caminos, la formula
  cerrada `i_k = C(n-k+1, k)`; (c) para estrellas `K_{1,s}`,
  `1, s+1, C(s,2), ..., C(s,s)`; (d) la deduplicacion por centro coincide con
  el minimo sobre todas las raices de la forma canonica; (e) los recuentos
  coinciden con A000081/A000055 hasta 10.
- `verify.py`: implementacion independiente (Python, enteros exactos) de los
  recuentos por transformada de Euler, formula de desenraizamiento
  `T = R - (R^2 - R(x^2))/2` y transformada de Euler de los arboles para
  bosques; para n <= 8 enumera TODOS los arboles etiquetados via secuencias de
  Prufer (8^6 = 262 144), los canoniza, calcula cada polinomio por fuerza bruta
  y comprueba unimodalidad (23 clases, 0 no unimodales). La salida
  `verify21.txt` reproduce los recuentos del barrido hasta n = 21.
- El predicado de unimodalidad se prueba ademas contra casos patologicos
  (`[1,2,1,2]` y `[2,1,2]` son rechazados; `[1,2,3,2,1]`, `[1,1,1]`,
  `[1,3,2,2]` son aceptados).

## 6. Reproducir

```sh
cd erdos/993
g++ -O3 -march=native -o trees_scan trees_scan.cpp
./trees_scan --selftest             # controles; debe imprimir SELFTEST OK
./trees_scan 21 21 > run21.txt      # barrido completo (40 s, 8 GB RSS)
python3 verify.py 21               # recuentos independientes
```

Salida clave (`run21.txt`, ultimas lineas):

```
n=21 rooted=35221832 free=2144505 expected_free=2144505 centre_rooted=5218861 oeis_rooted=35221832 oeis_free=2144505 time=38.24s
forests (multisets of free trees, 3490529 types):
  ...
  n=21 forests=5086638 expected=5086638 OK
forest sweep time=0.45s
trees:   all trees in range unimodal
forests: all forests in range unimodal
```

`/usr/bin/time -v`: `Elapsed 0:39.81`, `Maximum resident set size 8 041 264 kB`
(8.04 GB).

## 7. Obstaculo exacto para n = 22

En n = 21 el pool de arboles enraizados de tamano < 21 tiene 20 247 374
elementos y el pico medido es de 8.04 GB. Para n = 22 el pool es de
55 469 206 arboles enraizados (2.74 veces mas), luego se necesitarian del
orden de 22 GB: mas que los 14 GB de RAM de la maquina. El obstaculo es de
memoria, no matematico; con mas RAM el mismo programa llegaria mas lejos.

## 8. Que NO se ha probado

- No se demuestra el teorema para todo n; el resultado es un rango finito
  (n <= 21) por calculo exhaustivo.
- No se ha verificado la prueba anunciada en 2026 que menciona la pagina
  (LITERATURA, no comprobada aqui); #993 sigue ABIERTO como problema
  universal.
- La comprobacion de unimodalidad para n > 10 no tiene un verificador
  independiente polinomio por arbol (el certificado es el codigo + los
  recuentos validados contra OEIS/formulas + los controles hasta n = 10).
- No se aborda la otra pregunta de [AMSE87] (si todo patron unimodal se
  alcanza por algun grafo).

## 9. Etiquetas

- PROBADO (por calculo exhaustivo): todo arbol/bosque con <= 21 vertices es
  unimodal.
- EXACTO: aritmetica entera, generacion canonica sin duplicados y
  deduplicacion por comparacion exacta de cadenas; recuentos = A000055.
- LITERATURA: [AMSE87] (pregunta; falso en grafos generales), [Sc81]
  (aristas), articulo de 2026 que afirma una prueba (no verificada).
- ABIERTO: el caso general.

## 10. Resumen (una frase)

Barrido exhaustivo y exacto de los 3 490 529 arboles y 8 355 831 bosques con
hasta 21 vertices (recuentos = OEIS A000055/A005195) sin ningun contraejemplo,
con n = 22 fuera de alcance por memoria.
