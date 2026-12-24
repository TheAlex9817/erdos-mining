import Research.Basic

/-!
# Adapter: exact Formal Conjectures statement for Erdős Problem 130

The definitions and statement text below are copied from Formal Conjectures
(commit `d4399c9755950c03b62b547218037120d8d73865`, Lean v4.35):

* `FormalConjecturesForMathlib/Data/Set/Triplewise.lean` (`Triplewise`, `Set.Triplewise`)
* `FormalConjecturesForMathlib/Geometry/2d.lean` (`ℝ²` notation, the orientation
  instance, `NonTrilinear`, `NoFourConcyclic`, `InGeneralPosition`)
* `FormalConjecturesForMathlib/Combinatorics/SimpleGraph/UnitDistancePlaneGraph.lean`
  (`IntegerDistancePlaneGraph`)
* `FormalConjectures/ErdosProblems/130.lean` (the theorem statement)

Only the file headers are adapted to this project's Lean v4.31 syntax and the
enclosing namespace is renamed to `FC130` to avoid clashing with the starfleet
project's own `Erdos130` namespace.  The proposition text is unchanged.
-/

open scoped EuclideanGeometry

/-! ## Verbatim FC definitions -/

/-- Ternary `Triplewise` predicate (FC `Data/Set/Triplewise.lean`). -/
def Triplewise {α : Type*} (r : α → α → α → Prop) : Prop :=
  ∀ ⦃i j k⦄, i ≠ j → j ≠ k → i ≠ k → r i j k

namespace Set

/-- The ternary relation `r` holds triplewise on the set `s`
if `r x y z` for all *distinct* `x y z ∈ s`. -/
protected def Triplewise {α : Type*} (s : Set α) (r : α → α → α → Prop) : Prop :=
  ∀ ⦃x⦄, x ∈ s → ∀ ⦃y⦄, y ∈ s → ∀ ⦃z⦄, z ∈ s → x ≠ y → y ≠ z → x ≠ z → r x y z

end Set

/-- Notation from FC `Geometry/2d.lean`. -/
scoped[EuclideanGeometry] notation "ℝ²" => EuclideanSpace ℝ (Fin 2)

/-- Oriented angles make sense in 2d (FC `Geometry/2d.lean`). -/
noncomputable instance Module.orientedEuclideanSpaceFinTwo : Module.Oriented ℝ ℝ² (Fin 2) :=
  ⟨Basis.orientation <| PiLp.basisFun 2 _ _⟩

/-- Two dimensional euclidean space is two-dimensional (FC `Geometry/2d.lean`). -/
instance fact_finrank_euclideanSpace_fin_two : Fact (Module.finrank ℝ ℝ² = 2) :=
  ⟨finrank_euclideanSpace_fin⟩

namespace EuclideanGeometry

variable {V P : Type*} {n : ℕ}

variable [NormedAddCommGroup V] [InnerProductSpace ℝ V] [MetricSpace P] [NormedAddTorsor V P]

variable [Module.Oriented ℝ V (Fin 2)] [Fact (Module.finrank ℝ V = 2)] {p : Fin n → P}

/-- A subset `A` of points in the plane is non-trilinear
if it contains no three points that lie on the same line (FC `Geometry/2d.lean`). -/
def NonTrilinear (A : Set P) : Prop :=
  A.Triplewise (fun x y z ↦ ¬ Collinear ℝ {x, y, z})

/-- `NoFourConcyclic X` means that no four distinct points of `X` lie on a
common circle (FC `Geometry/2d.lean`). -/
def NoFourConcyclic (X : Set ℝ²) : Prop :=
  ∀ T ⊆ X, T.ncard = 4 → ¬Cospherical T

/-- A collection of points in the plane is in general position if no three
are collinear and no four lie on a circle (FC `Geometry/2d.lean`). -/
def InGeneralPosition (X : Set ℝ²) : Prop :=
  NonTrilinear X ∧ NoFourConcyclic X

end EuclideanGeometry

namespace SimpleGraph

/-- An integer distance graph in ℝ² (FC `UnitDistancePlaneGraph.lean`). -/
def IntegerDistancePlaneGraph (V : Set (EuclideanSpace ℝ (Fin 2))) : SimpleGraph V where
  Adj x y := ∃ n : ℕ, 0 < n ∧ Dist.dist x y = n
  symm.symm x y := by simp [_root_.dist_comm]
  loopless.irrefl x := by
    rintro ⟨n, hn, h⟩
    rw [_root_.dist_self, eq_comm, Nat.cast_eq_zero] at h
    lia

end SimpleGraph

/-! ## Bridge between the starfleet model `ℝ × ℝ` and `ℝ²` -/

namespace FC130

open EuclideanGeometry
open Erdos130.Circle

/-- The coordinate isometry `ℝ × ℝ → ℝ²`. -/
noncomputable def toE (p : ℝ × ℝ) : ℝ² := !₂[p.1, p.2]

/-- Its inverse. -/
noncomputable def ofE (x : ℝ²) : ℝ × ℝ := (x 0, x 1)

@[simp] lemma toE_apply_zero (p : ℝ × ℝ) : toE p 0 = p.1 := by simp [toE]
@[simp] lemma toE_apply_one (p : ℝ × ℝ) : toE p 1 = p.2 := by simp [toE]
@[simp] lemma ofE_apply (x : ℝ²) : ofE x = (x 0, x 1) := rfl

@[simp] lemma toE_ofE (x : ℝ²) : toE (ofE x) = x := by
  ext i; fin_cases i <;> simp [toE, ofE]

@[simp] lemma ofE_toE (p : ℝ × ℝ) : ofE (toE p) = p := by
  ext <;> simp [toE, ofE]

@[simp] lemma toE_ofLp_pair (x : ℝ²) : toE (x.ofLp 0, x.ofLp 1) = x := by
  simpa [ofE] using toE_ofE x

lemma toE_injective : Function.Injective toE := fun p q h => by
  simpa using congrArg ofE h

/-- Euclidean distance in coordinates. -/
lemma dist_toE (p q : ℝ × ℝ) :
    dist (toE p) (toE q) = Real.sqrt (Erdos130.sqDist p q) := by
  rw [EuclideanSpace.dist_eq]
  simp [toE, Erdos130.sqDist, Fin.sum_univ_two, Real.dist_eq, sq_abs]

lemma sqDist_nonneg (p q : ℝ × ℝ) : 0 ≤ Erdos130.sqDist p q := by
  simp only [Erdos130.sqDist]
  positivity

lemma sqDist_comm (p q : ℝ × ℝ) : Erdos130.sqDist p q = Erdos130.sqDist q p := by
  simp only [Erdos130.sqDist]
  ring

/-- Squared distance is the square of the Euclidean distance. -/
lemma sqDist_eq_dist_sq (p q : ℝ × ℝ) :
    Erdos130.sqDist p q = dist (toE p) (toE q) ^ 2 := by
  rw [dist_toE, Real.sq_sqrt (sqDist_nonneg p q)]

/-- Squared distance from an inverse image is the square of the Euclidean distance. -/
lemma sqDist_ofE (o : ℝ²) (p : ℝ × ℝ) :
    Erdos130.sqDist (ofE o) p = dist o (toE p) ^ 2 := by
  rw [sqDist_comm, sqDist_eq_dist_sq, toE_ofE, dist_comm (toE p) o]

lemma sqDist_eq_zero_iff {p q : ℝ × ℝ} : Erdos130.sqDist p q = 0 ↔ p = q := by
  constructor
  · intro h
    have h2 : dist (toE p) (toE q) ^ 2 = 0 := by
      rw [← sqDist_eq_dist_sq, h]
    have h3 : dist (toE p) (toE q) * dist (toE p) (toE q) = 0 := by
      simpa [pow_two] using h2
    have : dist (toE p) (toE q) = 0 := mul_self_eq_zero.mp h3
    exact toE_injective (by simpa using this)
  · rintro rfl
    simp [Erdos130.sqDist]

/-- Collinearity in the Euclidean plane implies the coordinate determinant vanishes. -/
lemma orient_eq_zero_of_collinear {x y z : ℝ²}
    (h : Collinear ℝ ({x, y, z} : Set ℝ²)) :
    (y 0 - x 0) * (z 1 - x 1) - (y 1 - x 1) * (z 0 - x 0) = 0 := by
  have hx : x ∈ ({x, y, z} : Set ℝ²) := by simp
  obtain ⟨v, hv⟩ := (collinear_iff_of_mem hx).mp h
  obtain ⟨r₁, hr₁⟩ := hv y (by simp)
  obtain ⟨r₂, hr₂⟩ := hv z (by simp)
  have hy : y - x = r₁ • v := by rw [hr₁]; simp
  have hz : z - x = r₂ • v := by rw [hr₂]; simp
  have h0 : (y - x) 0 = r₁ * v 0 := by rw [hy]; simp
  have h1 : (y - x) 1 = r₁ * v 1 := by rw [hy]; simp
  have h2 : (z - x) 0 = r₂ * v 0 := by rw [hz]; simp
  have h3 : (z - x) 1 = r₂ * v 1 := by rw [hz]; simp
  simp only [Pi.sub_apply] at h0 h1 h2 h3
  rw [show y 0 - x 0 = (y - x) 0 from rfl, show z 1 - x 1 = (z - x) 1 from rfl,
    show y 1 - x 1 = (y - x) 1 from rfl, show z 0 - x 0 = (z - x) 0 from rfl,
    h0, h1, h2, h3]
  ring

/-- Coordinate determinant equals the starfleet orientation determinant. -/
lemma orient_toE (p q r : ℝ × ℝ) :
    (toE q 0 - toE p 0) * (toE r 1 - toE p 1) -
      (toE q 1 - toE p 1) * (toE r 0 - toE p 0) = Erdos130.Circle.orient p q r := by
  simp [toE, Erdos130.Circle.orient]
  ring

/-- Euclidean collinearity of three mapped points implies starfleet collinearity. -/
lemma collinear_toE {p q r : ℝ × ℝ}
    (h : Collinear ℝ ({toE p, toE q, toE r} : Set ℝ²)) :
    Erdos130.Collinear p q r := by
  have h0 := orient_eq_zero_of_collinear h
  rw [orient_toE] at h0
  exact (Erdos130.Circle.collinear_iff_orient_eq_zero p q r).mpr h0

/-- Four cospherical points give starfleet's `Concyclic4` on the pulled-back points. -/
lemma concyclic4_of_cospherical {A : Set (ℝ × ℝ)} {T : Set ℝ²}
    (hT : T ⊆ toE '' A) (hcard : T.ncard = 4) (hcos : Cospherical T) :
    ∃ p q r s, p ∈ A ∧ q ∈ A ∧ r ∈ A ∧ s ∈ A ∧
      p ≠ q ∧ p ≠ r ∧ p ≠ s ∧ q ≠ r ∧ q ≠ s ∧ r ≠ s ∧
      Erdos130.Concyclic4 p q r s := by
  obtain ⟨x, y, z, w, hxy, hxz, hxw, hyz, hyw, hzw, hTeq⟩ := Set.ncard_eq_four.mp hcard
  have hxT : x ∈ T := by rw [hTeq]; simp
  have hyT : y ∈ T := by rw [hTeq]; simp
  have hzT : z ∈ T := by rw [hTeq]; simp
  have hwT : w ∈ T := by rw [hTeq]; simp
  obtain ⟨p, hp, hpx⟩ := hT hxT
  obtain ⟨q, hq, hqy⟩ := hT hyT
  obtain ⟨r, hr, hrz⟩ := hT hzT
  obtain ⟨s, hs, hsw⟩ := hT hwT
  have hpq : p ≠ q := by rintro rfl; exact hxy (hpx.symm.trans hqy)
  have hpr : p ≠ r := by rintro rfl; exact hxz (hpx.symm.trans hrz)
  have hps : p ≠ s := by rintro rfl; exact hxw (hpx.symm.trans hsw)
  have hqr : q ≠ r := by rintro rfl; exact hyz (hqy.symm.trans hrz)
  have hqs : q ≠ s := by rintro rfl; exact hyw (hqy.symm.trans hsw)
  have hrs : r ≠ s := by rintro rfl; exact hzw (hrz.symm.trans hsw)
  obtain ⟨center, radius, hcenter⟩ := hcos
  have hx' : dist center (toE p) = radius := by
    simpa [dist_comm, hpx.symm] using hcenter x hxT
  have hy' : dist center (toE q) = radius := by
    simpa [dist_comm, hqy.symm] using hcenter y hyT
  have hz' : dist center (toE r) = radius := by
    simpa [dist_comm, hrz.symm] using hcenter z hzT
  have hw' : dist center (toE s) = radius := by
    simpa [dist_comm, hsw.symm] using hcenter w hwT
  refine ⟨p, q, r, s, hp, hq, hr, hs, hpq, hpr, hps, hqr, hqs, hrs, ofE center, ?_, ?_⟩
  · calc Erdos130.sqDist (ofE center) p = dist center (toE p) ^ 2 := sqDist_ofE _ _
      _ = radius ^ 2 := by rw [hx']
      _ = dist center (toE q) ^ 2 := by rw [hy']
      _ = Erdos130.sqDist (ofE center) q := (sqDist_ofE _ _).symm
  · constructor
    · calc Erdos130.sqDist (ofE center) p = dist center (toE p) ^ 2 := sqDist_ofE _ _
        _ = radius ^ 2 := by rw [hx']
        _ = dist center (toE r) ^ 2 := by rw [hz']
        _ = Erdos130.sqDist (ofE center) r := (sqDist_ofE _ _).symm
    · calc Erdos130.sqDist (ofE center) p = dist center (toE p) ^ 2 := sqDist_ofE _ _
        _ = radius ^ 2 := by rw [hx']
        _ = dist center (toE s) ^ 2 := by rw [hw']
        _ = Erdos130.sqDist (ofE center) s := (sqDist_ofE _ _).symm

/-! ## Graph bridge -/

lemma adjacent_iff_graph_adj {A : Set (ℝ × ℝ)} (a b : A) :
    Erdos130.Adjacent a.1 b.1 ↔
      (SimpleGraph.IntegerDistancePlaneGraph (toE '' A)).Adj
        ⟨toE a.1, ⟨a.1, a.2, rfl⟩⟩ ⟨toE b.1, ⟨b.1, b.2, rfl⟩⟩ := by
  constructor
  · rintro ⟨-, n, hn, hsq⟩
    refine ⟨n, hn, ?_⟩
    change dist (toE a.1) (toE b.1) = (n : ℝ)
    rw [dist_toE, hsq, Real.sqrt_sq (by positivity)]
  · rintro ⟨n, hn, hd⟩
    have hd' : dist (toE a.1) (toE b.1) = (n : ℝ) := by simpa [Subtype.dist_eq] using hd
    have hne : a.1 ≠ b.1 := by
      intro h
      rw [h, dist_self] at hd'
      have : (n : ℝ) = 0 := hd'.symm
      exact hn.ne' (by exact_mod_cast this)
    refine ⟨hne, n, hn, ?_⟩
    have h2 : dist (toE a.1) (toE b.1) ^ 2 = Erdos130.sqDist a.1 b.1 := by
      rw [dist_toE, Real.sq_sqrt (sqDist_nonneg _ _)]
    rw [hd'] at h2
    exact h2.symm

lemma hasKColoring_iff_colorable (A : Set (ℝ × ℝ)) (k : ℕ) :
    Erdos130.HasKColoring A k ↔
      (SimpleGraph.IntegerDistancePlaneGraph (toE '' A)).Colorable k := by
  constructor
  · rintro ⟨color, hcolor⟩
    have hmem : ∀ x : toE '' A, ofE x.1 ∈ A := by
      rintro ⟨x, hx⟩
      obtain ⟨a, ha, rfl⟩ := hx
      rwa [ofE_toE]
    refine ⟨SimpleGraph.Coloring.mk
      (fun x : toE '' A => color ⟨ofE x.1, hmem x⟩) ?_⟩
    rintro ⟨x, hx⟩ ⟨y, hy⟩ hadj
    have hxa : toE (ofE x) = x := toE_ofE x
    have hya : toE (ofE y) = y := toE_ofE y
    have e1 : (⟨toE (ofE x), ⟨ofE x, hmem ⟨x, hx⟩, rfl⟩⟩ : toE '' A) = ⟨x, hx⟩ :=
      Subtype.ext hxa
    have e2 : (⟨toE (ofE y), ⟨ofE y, hmem ⟨y, hy⟩, rfl⟩⟩ : toE '' A) = ⟨y, hy⟩ :=
      Subtype.ext hya
    have hadj' : Erdos130.Adjacent (ofE x) (ofE y) := by
      apply (adjacent_iff_graph_adj (A := A) ⟨ofE x, hmem ⟨x, hx⟩⟩
        ⟨ofE y, hmem ⟨y, hy⟩⟩).mpr
      rw [e1, e2]
      exact hadj
    exact hcolor _ _ hadj'
  · rintro ⟨c⟩
    refine ⟨fun a => c ⟨toE a.1, ⟨a.1, a.2, rfl⟩⟩, fun x y hxy => ?_⟩
    exact c.valid ((adjacent_iff_graph_adj x y).mp hxy)

lemma chromaticNumber_eq_top_of_no_coloring (A : Set (ℝ × ℝ))
    (h : ∀ k, ¬ Erdos130.HasKColoring A k) :
    (SimpleGraph.IntegerDistancePlaneGraph (toE '' A)).chromaticNumber = ⊤ := by
  have hempty : {n | (SimpleGraph.IntegerDistancePlaneGraph (toE '' A)).Colorable n} =
      (∅ : Set ℕ) := by
    ext n
    simp only [Set.mem_setOf_eq, Set.mem_empty_iff_false, iff_false]
    intro hc
    exact h n ((hasKColoring_iff_colorable A n).mpr hc)
  rw [SimpleGraph.chromaticNumber_eq_biInf, hempty]
  simp

/-! ## The Formal Conjectures statement -/

theorem erdos_130 :
    ∃ A : Set ℝ², A.Infinite ∧ InGeneralPosition A ∧
      (SimpleGraph.IntegerDistancePlaneGraph A).chromaticNumber = ⊤ := by
  obtain ⟨A, hAinf, hAgen, hAnocolor⟩ := Erdos130.erdos130_infinite_chromatic
  refine ⟨toE '' A, ?_, ?_, ?_⟩
  · exact Set.infinite_of_injOn_mapsTo (fun x _ y _ h => toE_injective h)
      (fun x hx => ⟨x, hx, rfl⟩) hAinf
  · constructor
    · -- NonTrilinear
      intro x hx y hy z hz hxy hyz hxz
      obtain ⟨a, ha, rfl⟩ := hx
      obtain ⟨b, hb, rfl⟩ := hy
      obtain ⟨c, hc, rfl⟩ := hz
      have hab : a ≠ b := fun h => hxy (by rw [h])
      have hbc : b ≠ c := fun h => hyz (by rw [h])
      have hac : a ≠ c := fun h => hxz (by rw [h])
      exact fun hcol => hAgen.1 ha hb hc hab hac hbc (collinear_toE hcol)
    · -- NoFourConcyclic
      intro T hT hcard hcos
      have hT' : T ⊆ toE '' A := hT
      obtain ⟨p, q, r, s, hp, hq, hr, hs, hpq, hpr, hps, hqr, hqs, hrs, hcyc⟩ :=
        concyclic4_of_cospherical hT' hcard hcos
      exact hAgen.2 hp hq hr hs hpq hpr hps hqr hqs hrs hcyc
  · exact chromaticNumber_eq_top_of_no_coloring A hAnocolor

end FC130

#print axioms FC130.erdos_130
