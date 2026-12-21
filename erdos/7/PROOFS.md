# Lemas rigurosos (Erdős #7)

Convención: un *sistema de cobertura* es una familia finita de clases
a_i (mod m_i) cuya unión es todo ℤ.  L = mcm(m_1,...,m_k).

Etiquetas: **PROBADO** = demostrado aquí por completo; **EXACTO** = cálculo
exhaustivo por ordenador reproducible; **LITERATURA** = conocido en la
literatura (verificado en la web cuando se indica, sin leer los artículos
originales); **ABIERTO** = sin
demostración conocida.

## L1 (densidad) [PROBADO]

Si {a_i (mod m_i)} cubre ℤ y c(r) = #{i : r ≡ a_i (mod m_i)} para
r ∈ [0,L), entonces c(r) ≥ 1 y

    Σ_r c(r) = L · Σ_i 1/m_i.

En particular Σ_i 1/m_i ≥ 1.

*Prueba.* Para cada i, la clase a_i (mod m_i) aporta exactamente L/m_i
residuos en [0,L), y la unión es todo. ∎

## L2 (igualdad ⇒ sistema exacto) [PROBADO]

Si además Σ_i 1/m_i = 1, entonces c(r) = 1 para todo r: las clases son
disjuntas dos a dos (sistema exacto).

*Prueba.* c(r) ≥ 1 y el promedio de c en [0,L) es exactamente 1. ∎

## T3 (Mirsky–Newman) [PROBADO]

No existe ningún sistema exacto de cobertura de ℤ con módulos distintos > 1.

*Prueba.* Tomemos 0 ≤ a_i < m_i y sea m_k el mayor módulo (único, por ser
distintos).  Como las clases son disjuntas y cubren ℤ, cada n ≥ 0 se escribe
de forma única n = a_i + t·m_i, luego como series formales

    Σ_i x^{a_i}/(1 - x^{m_i}) = 1/(1 - x).

Sea ζ una raíz primitiva m_k-ésima de la unidad.  Para i < k se tiene
ζ^{m_i} ≠ 1, porque el orden de ζ es m_k y m_i < m_k; por tanto esos
términos son analíticos en x = ζ.  El término i = k tiene un polo simple en
ζ, ya que 1 - x^{m_k} se anula simple allí (derivada -m_k·ζ^{m_k-1} ≠ 0).
Pero 1/(1-x) es finito en ζ.  Contradicción. ∎

## C4 [PROBADO]

Todo sistema de cobertura con módulos distintos cumple Σ_i 1/m_i > 1
estrictamente.

*Prueba.* L1 + L2 + T3. ∎

## T5 (reformulación profinita: el 2-ádico no obstruye) [PROBADO]

Sean ℤ̂ = ∏_p ℤ_p y ℤ_odd = ∏_{p impar} ℤ_p.

(i) Una familia finita de clases a_i (mod m_i) cubre ℤ si y sólo si cubre ℤ̂.
(ii) Si todo m_i es impar, cada clase a (mod m) es igual a U × ℤ_2 con
     U = {x ∈ ℤ_odd : x ≡ a (mod m)}.
(iii) Por tanto, si todos los módulos son impares, cubrir ℤ equivale a
     cubrir ℤ_odd con las U_i.  En particular la condición no depende de la
     coordenada 2-ádica.

*Prueba.* (i) ℤ es denso en ℤ̂; cada clase es abierta y cerrada (clopen); una
unión finita de clopen que contiene a un denso es todo ℤ̂.  El recíproco es
inmediato porque ℤ ⊂ ℤ̂.
(ii) En ℤ̂, a (mod m) = ∏_p {x_p ≡ a (mod p^{v_p(m)})}.  Para p = 2 se tiene
v_2(m) = 0, así que ese factor es ℤ_2; los demás dependen sólo de ℤ_odd.
(iii) ℤ̂ = ℤ_odd × ℤ_2 y las clases son U_i × ℤ_2, cuya unión es
(∪ U_i) × ℤ_2. ∎

*Consecuencia.*  Cualquier intento de demostrar imposibilidad usando sólo
ℤ_2 (paridad, valoración 2-ádica, medida 2-ádica) está condenado de antemano.

## T6 (ningún argumento de medida puede resolverlo) [PROBADO]

Sea μ una medida de probabilidad cualquiera en ℤ_odd y {U_i} un sistema de
cobertura.  Entonces Σ_i μ(U_i) ≥ 1.

*Prueba.* Σ_i μ(U_i) = ∫ #{i : x ∈ U_i} dμ(x) ≥ ∫ 1 dμ = 1, porque todo x
está cubierto al menos una vez. ∎

Es decir: no existe una medida que «vea» la cobertura como imposible; el
método de medida puro no puede separar el caso impar del general.

## T7 (mínimo número de módulos) [PROBADO]

Todo sistema de cobertura con módulos impares distintos > 1 tiene k ≥ 7.

*Prueba.* Los seis recíprocos mayores posibles son
1/3+1/5+1/7+1/9+1/11+1/13 = 43024/45045 < 1.  Con k ≤ 6 la suma es < 1 y
L1 da contradicción. ∎

## T8 (encuadre por inclusión–exclusión) [PROBADO]

Para un conjunto fijo S de módulos y residuos a_m ∈ [0,m), sea c(T) = 1 si
las clases de T son compatibles por el teorema chino del resto (a_m ≡ a_m'
mód. mcd(m,m') para todo par) y 0 si no.  Entonces las clases cubren ℤ si y
sólo si

    Σ_{T ⊆ S} (-1)^{|T|} · (L/mcm(T)) · c(T) = 0.

*Prueba.* Inclusión–exclusión aplicada al complemento de la unión; la
intersección de las clases de T tiene L/mcm(T) elementos módulo L si son
compatibles y 0 si no. ∎

*Observación (paridad).* Reduciendo T8 módulo 2, como L/mcm(T) es impar,
el número de subconjuntos compatibles de S debe ser par.  Es una condición
necesaria barata pero débil.

## O9 (por qué el argumento de raíces de la unidad no se extiende) [PROBADO]

Para un sistema de cobertura (no exacto),

    F(x) = Σ_i x^{a_i}/(1 - x^{m_i}) - 1/(1 - x)

tiene coeficientes ≥ 0, no es cero, y el polo del término del módulo máximo
en ζ no se cancela.  Pero eso no contradice nada: F no es idénticamente cero
y sus coeficientes son no negativos.  T3 usa decisivamente la igualdad.

## Estado del problema [ABIERTO]

La existencia de un sistema de cobertura con todos los módulos impares
(distintos) y > 1 es el problema Erdős #7 y está abierta (erdosproblems.com/7,
consultado el 2026-12-21).  Resultados conocidos: Hough–Nielsen [HoNi19]
prueban que algún módulo es divisible por 2 o 3; Balister–Bollobás–Morris–
Sahasrabudhe–Tiba [BBMST22] prueban que si existe una cobertura impar su mcm
es divisible por 9 o 15 y que el caso squarefree es imposible.  Sin la condición
de módulos distintos sería trivial (0,1,2 mód 3 cubren ℤ).  Este documento
no resuelve el problema: sólo fija el marco y la frontera computacional.

## T9 (no existe un hueco uniforme de densidad) [PROBADO]

Sea K la familia de conjuntos S de módulos impares distintos ≥ 3 con
Σ_{m∈S} 1/m ≥ 1 que son inclusión-minimales.  Entonces

    inf_{S ∈ K} Σ_{m∈S} 1/m = 1.

*Prueba.* La cota ≥ 1 es la definición.  Para ε > 0 tomemos X impar con
1/X < ε y A = {m impar : X < m ≤ Y}, con Y el mínimo impar tal que
Σ_{m∈A} 1/m ≥ 1 (existe porque la armónica sobre impares diverge).  Sea s
esa suma.  Al quitar Y la suma baja de 1, luego s < 1 + 1/Y ≤ 1 + 1/X < 1 + ε.
Cualquier subconjunto inclusión-minimal T ⊆ A con Σ_{m∈T} 1/m ≥ 1 cumple
1 ≤ Σ_{m∈T} 1/m ≤ s < 1 + ε. ∎

*Consecuencia.*  Ninguna demostración de imposibilidad puede apoyarse en un
hueco uniforme del tipo Σ 1/m ≥ 1 + δ.  Los valores **EXACTO** calculados
(M = 21, 33, 45) muestran que el hueco decae muy deprisa:
2.75·10⁻³, 4.0·10⁻⁶, 1.4·10⁻⁷.
