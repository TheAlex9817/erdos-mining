/-
An independent adapter from the kernel-checked OpenAI theorem
`OAI.WeakPinned.exists_pin_eventually` to the exact statement of Erdős 604
as carried by Formal Conjectures (FormalConjectures/ErdosProblems/604.lean).

The two definitions below are copied verbatim from Formal Conjectures
(FormalConjecturesForMathlib/Geometry/Metric.lean and
FormalConjectures/ErdosProblems/604.lean), with the Euclidean plane written
as `EuclideanSpace ℝ (Fin 2)`.
-/
import OAI.Geometry.PinnedDistances.Pins

open Filter
open scoped Topology Finset

namespace Erdos604Target

abbrev Plane := EuclideanSpace ℝ (Fin 2)

open Classical in
/-- Number of distinct distances from `pt` to the other points of `points`. -/
noncomputable def distinctDistancesFrom (points : Finset Plane) (pt : Plane) : ℕ :=
  #((points.erase pt).image fun x => dist x pt)

/-- The pinned distance function: least, over `n`-point sets, of the largest
number of distinct distances seen from one of their points. -/
noncomputable def pinnedDistinctDistances (n : ℕ) : ℕ :=
  sInf {m : ℕ | ∃ A : Finset Plane, #A = n ∧ A.sup (distinctDistancesFrom A) = m}

/-- The local distance set of the proof is the target's distance count. -/
theorem distances_card_eq (P : Finset Plane) (x : Plane) :
    (OAI.WeakPinned.distances P x).card = distinctDistancesFrom P x := by
  rfl

/-- The weak Erdős 604 statement, derived from the kernel-checked
`exists_pin_eventually`. -/
theorem erdos_604 :
    ∀ ε : ℝ, 0 < ε → ∀ᶠ n : ℕ in atTop,
      (n : ℝ) ^ (1 - ε) ≤ (pinnedDistinctDistances n : ℝ) := by
  classical
  intro ε hε
  have h := OAI.WeakPinned.exists_pin_eventually ε hε
  rw [eventually_atTop] at h
  obtain ⟨N, hN⟩ := h
  refine eventually_atTop.2 ⟨max N 1, fun n hn => ?_⟩
  have hnN : N ≤ n := le_trans (le_max_left _ _) hn
  have hne : {m : ℕ | ∃ A : Finset Plane, #A = n ∧ A.sup (distinctDistancesFrom A) = m}.Nonempty := by
    obtain ⟨A, hA⟩ := Finset.exists_card_eq (α := Plane) n
    exact ⟨_, A, hA, rfl⟩
  have hb : ∀ m ∈ {m : ℕ | ∃ A : Finset Plane, #A = n ∧ A.sup (distinctDistancesFrom A) = m},
      (n : ℝ) ^ (1 - ε) ≤ (m : ℝ) := by
    rintro m ⟨A, hA, rfl⟩
    obtain ⟨x, hx, hxd⟩ := hN n hnN A hA
    have hxd' : (n : ℝ) ^ (1 - ε) ≤ (distinctDistancesFrom A x : ℝ) := by
      rwa [hA, distances_card_eq] at hxd
    have hsup : distinctDistancesFrom A x ≤ A.sup (distinctDistancesFrom A) :=
      Finset.le_sup hx
    exact hxd'.trans (by exact_mod_cast hsup)
  exact hb _ (Nat.sInf_mem hne)

end Erdos604Target
