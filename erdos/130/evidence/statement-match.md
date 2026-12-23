# Statement match: Erdős #130 (Formal Conjectures vs starfleet)

- FC file: `FormalConjectures/ErdosProblems/130.lean`, local mirror
  `/home/alexis/Documentos/git/General/erdos/survey/fc`, FC commit
  `d4399c9755950c03b62b547218037120d8d73865`, sha256
  `2178ac63c2f91d54ac50cdfe6770844b8cd4d408a4333ff92d4e45a699c6ce96`.
- Starfleet source: williamjblair/lean-proofs @
  `4f915a323443bfb1709a6805a013812016dca88a`,
  `starfleet/erdos-130/Research/Basic.lean` (`Erdos130.erdos130_infinite_chromatic`).
- Adapter: `Adapter/FC130.lean` (in the build workspace; copy to `evidence/`).
  Compile status: **pending** (not yet compiled).

## FC proposition (verbatim)

```lean
theorem erdos_130 :
    ∃ A : Set ℝ², A.Infinite ∧ InGeneralPosition A ∧
      (IntegerDistancePlaneGraph A).chromaticNumber = ⊤
```

with (FC `FormalConjecturesForMathlib`, same commit)

```lean
scoped[EuclideanGeometry] notation "ℝ²" => EuclideanSpace ℝ (Fin 2)

def NonTrilinear (A : Set P) : Prop :=
  A.Triplewise (fun x y z ↦ ¬ Collinear ℝ {x, y, z})

def NoFourConcyclic (X : Set ℝ²) : Prop :=
  ∀ T ⊆ X, T.ncard = 4 → ¬Cospherical T

def InGeneralPosition (X : Set ℝ²) : Prop :=
  NonTrilinear X ∧ NoFourConcyclic X

protected def Set.Triplewise (s : Set α) (r : α → α → α → Prop) : Prop :=
  ∀ ⦃x⦄, x ∈ s → ∀ ⦃y⦄, y ∈ s → ∀ ⦃z⦄, z ∈ s → x ≠ y → y ≠ z → x ≠ z → r x y z

def IntegerDistancePlaneGraph (V : Set (EuclideanSpace ℝ (Fin 2))) : SimpleGraph V where
  Adj x y := ∃ n : ℕ, 0 < n ∧ dist x y = n
  ...
```

## Starfleet proposition

```lean
theorem erdos130_infinite_chromatic :
    ∃ A : Set Point,
      A.Infinite ∧ GeneralPosition A ∧ ∀ k : ℕ, ¬ HasKColoring A k
```

with `Point := ℝ × ℝ`, `sqDist p q := (p.1-q.1)^2 + (p.2-q.2)^2`,
`Collinear p q r := (q.1-p.1)*(r.2-p.2) = (q.2-p.2)*(r.1-p.1)`,
`Concyclic4 p q r s := ∃ o, sqDist o p = sqDist o q ∧ sqDist o p = sqDist o r ∧ sqDist o p = sqDist o s`,
`GeneralPosition A := (no three collinear) ∧ (no four concyclic)`,
`Adjacent p q := p ≠ q ∧ ∃ n, 0 < n ∧ sqDist p q = n^2`,
`HasKColoring A k := ∃ color : A → Fin k, ∀ x y : A, Adjacent x.1 y.1 → color x ≠ color y`.

## Bridge (proved in the adapter)

1. `toE : ℝ × ℝ → ℝ²`, `toE p := !₂[p.1, p.2]`, with inverse
   `ofE x := (x 0, x 1)`; both round-trips are `rfl`-level.
2. `dist (toE p) (toE q) = Real.sqrt (sqDist p q)`, hence
   `sqDist p q = dist (toE p) (toE q)^2`.
3. `Collinear ℝ {toE p, toE q, toE r} → Erdos130.Collinear p q r`: a collinear
   set has vector span rank ≤ 1, so `(q-p)` and `(r-p)` are both multiples of
   one vector, hence the coordinate determinant vanishes; the determinant is
   exactly `Erdos130.orient`, which is equivalent to `Erdos130.Collinear`.
4. `Cospherical T → T.ncard = 4 → T ⊆ toE '' A → ∃ p q r s ∈ A` pairwise
   distinct with `Concyclic4 p q r s`: write `T = {x,y,z,w}`, pull back the four
   points and the circle center, and rewrite `dist = radius` as
   `sqDist = radius^2`.
5. `Adjacent a b ↔ IntegerDistancePlaneGraph (toE '' A).Adj (toE a) (toE b)`
   using `dist = n ↔ sqDist = n^2` (`n > 0`).
6. `HasKColoring A k ↔ (IntegerDistancePlaneGraph (toE '' A)).Colorable k`
   (`Colorable k = Nonempty (Coloring (Fin k))`, a coloring being a function
   on vertices that separates adjacent vertices).
7. `(∀ k, ¬ Colorable k) → chromaticNumber = ⊤`, because
   `chromaticNumber := ⨅ n ∈ setOf Colorable, (n : ℕ∞)` and the index set is
   empty.

## Scope

FC #130 formalizes the "infinite chromatic number" part of the problem only;
the clique-number question is explicitly out of scope in both FC's comment
and the starfleet theorem. The adapter claims exactly the FC proposition.
