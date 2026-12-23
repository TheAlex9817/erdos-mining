/-
Adapter from the OpenAI challenge statement to the Formal Conjectures proposition.

The Formal Conjectures statement of Erdős #3
(`FormalConjectures/ErdosProblems/3.lean`, formal-conjectures d4399c9, 2026-12-21) is:

  theorem erdos_3 : ∀ A : Set ℕ,
      (¬ Summable fun a : A ↦ 1 / (a : ℝ)) →
      ∃ᶠ (k : ℕ) in Filter.atTop, ∃ S ⊆ A, IsAPOfLength S k

`Set.IsAPOfLength` is not present in any Mathlib source snapshot available in this
environment (d13f23b7, v4.35.0, 56a0058), so it is ported here with its evident
meaning: S is exactly a k-term arithmetic progression with positive step. The bridge
`HasAP A k ↔ ∃ S ⊆ A, IsAPOfLength S k` is proved in both directions for k ≥ 1, so
nothing hides in the ported predicate.
-/
import ComparatorChallenges.ErdosReciprocal

namespace Erdos3Adapter

open Filter

/-- Local port of `Set.IsAPOfLength`: `S` is exactly the `k`-term arithmetic progression
with first term `a` and positive common difference `d`. -/
def IsAPOfLength (S : Set ℕ) (k : ℕ) : Prop :=
  ∃ a d : ℕ, 0 < d ∧ S = {x : ℕ | ∃ i, i < k ∧ x = a + i * d}

/-- The challenge's `HasAP` and the Formal Conjectures formulation
`∃ S ⊆ A, IsAPOfLength S k` agree for every positive length. -/
theorem hasAP_iff_exists_isAPOfLength {A : Set ℕ} {k : ℕ} (_hk : 1 ≤ k) :
    OAI.Erdos3.HasAP A k ↔ ∃ S ⊆ A, IsAPOfLength S k := by
  constructor
  · rintro ⟨a, d, hd, hA⟩
    exact ⟨{x : ℕ | ∃ i, i < k ∧ x = a + i * d}, by rintro x ⟨i, hi, rfl⟩; exact hA i hi,
      a, d, hd, rfl⟩
  · rintro ⟨S, hSA, a, d, hd, rfl⟩
    exact ⟨a, d, hd, fun i hi => hSA ⟨i, hi, rfl⟩⟩

/-- Summability transfer between the subtype sum used by Formal Conjectures and the
indicator series `reciprocalTerm` used by the challenge statement. -/
theorem summable_subtype_iff_reciprocalTerm (A : Set ℕ) :
    Summable (fun a : A => 1 / (a : ℝ)) ↔ Summable (OAI.Erdos3.reciprocalTerm A) := by
  rw [show (fun a : A => 1 / (a : ℝ)) = (fun n : ℕ => 1 / (n : ℝ)) ∘ Subtype.val from rfl]
  rw [summable_subtype_iff_indicator]
  rw [show A.indicator (fun n : ℕ => 1 / (n : ℝ)) = OAI.Erdos3.reciprocalTerm A by
    funext n
    by_cases hn : n ∈ A <;>
      simp [Set.indicator, OAI.Erdos3.reciprocalTerm, hn, one_div]]

/-- The Formal Conjectures `erdos_3` proposition, derived from the challenge theorem. -/
theorem erdos_3_of_reciprocalProgressionTheorem
    (h : OAI.Erdos3.ReciprocalProgressionTheorem) :
    ∀ A : Set ℕ,
      (¬ Summable fun a : A ↦ 1 / (a : ℝ)) →
      ∃ᶠ (k : ℕ) in Filter.atTop, ∃ S ⊆ A, IsAPOfLength S k := by
  intro A hA
  have hA' : ¬ Summable (OAI.Erdos3.reciprocalTerm A) :=
    fun hs => hA ((summable_subtype_iff_reciprocalTerm A).mpr hs)
  rw [frequently_atTop]
  intro N
  refine ⟨max N 1, le_max_left _ _, ?_⟩
  exact (hasAP_iff_exists_isAPOfLength (le_max_right _ _)).mp (h A hA' (max N 1))

/-- Same derivation from the challenge module's (sorry'd) theorem: only for showing
that the axiom instrument reports `sorryAx`, never as evidence. -/
theorem erdos_3_from_challenge_sorry :
    ∀ A : Set ℕ,
      (¬ Summable fun a : A ↦ 1 / (a : ℝ)) →
      ∃ᶠ (k : ℕ) in Filter.atTop, ∃ S ⊆ A, IsAPOfLength S k :=
  erdos_3_of_reciprocalProgressionTheorem OAI.Erdos3.manuscriptReciprocalProgressionTheorem

/-- Non-vacuity: the hypothesis of `erdos_3` is satisfiable (harmonic over `univ`). -/
theorem not_summable_univ :
    ¬ Summable fun a : (Set.univ : Set ℕ) ↦ 1 / (a : ℝ) := by
  rw [summable_subtype_iff_reciprocalTerm]
  rw [show OAI.Erdos3.reciprocalTerm (Set.univ : Set ℕ) = fun n : ℕ => (n : ℝ)⁻¹ from ?_]
  · exact Real.not_summable_natCast_inv
  · funext n; simp [OAI.Erdos3.reciprocalTerm]

/-- `HasAP` is not vacuous: the empty set has no one-term progression. -/
theorem not_hasAP_empty : ¬ OAI.Erdos3.HasAP (∅ : Set ℕ) 1 := by
  rintro ⟨a, d, hd, h⟩
  exact absurd (h 0 (by omega)) (by simp)

#print axioms erdos_3_of_reciprocalProgressionTheorem
#print axioms OAI.Erdos3.manuscriptReciprocalProgressionTheorem
#print axioms erdos_3_from_challenge_sorry

end Erdos3Adapter
