import Research.Basic

/-!
# Adapter: exact Formal Conjectures statement for Erdős Problem 254

The definitions and statement text below are copied from
`FormalConjectures/ErdosProblems/254.lean` (Formal Conjectures commit
`d4399c9755950c03b62b547218037120d8d73865`, Lean v4.35), with `distToNearestInt`
taken from `FormalConjecturesForMathlib/Data/Real/NearestInt.lean` of the same
commit:

```lean
noncomputable def distToNearestInt (x : ℝ) : ℝ := |x - round x|
```

Definitions are from Formal Conjectures, Copyright The Formal Conjectures
Authors, Apache-2.0.  Only the file header is adapted to Lean v4.31 and the
enclosing namespace is renamed to `FC254` to avoid a clash with the starfleet
project.  The proposition text is unchanged.
-/

open Filter Set

namespace FC254

/-- The distance from a real number to the nearest integer. -/
noncomputable def distToNearestInt (x : ℝ) : ℝ := |x - round x|

/-- An integer `n` can be written as a sum of distinct elements of `A`. -/
def IsSumOfDistinct (A : Set ℕ) (n : ℕ) : Prop :=
  ∃ S : Finset ℕ, (S : Set ℕ) ⊆ A ∧ S.sum (fun x ↦ x) = n

/-! ## Bridge lemmas -/

theorem distToNearestInt_nonneg (x : ℝ) : 0 ≤ distToNearestInt x := abs_nonneg _

theorem distToNearestInt_eq (x : ℝ) :
    distToNearestInt x = Erdos254.nearestIntegerDistance x := by
  rw [distToNearestInt, Erdos254.nearestIntegerDistance, abs_sub_round_eq_min]

theorem countingFunction_eq_ncard (A : Set ℕ) (x : ℕ) :
    Erdos254.countingFunction A x = (A ∩ Icc 1 x).ncard := by
  classical
  simp only [Erdos254.countingFunction]
  rw [(Set.ncard_coe_finset ((Finset.Icc 1 x).filter (fun n => n ∈ A))).symm]
  rw [show ((Finset.Icc 1 x).filter (fun n => n ∈ A) : Set ℕ) = A ∩ Icc 1 x from by
    ext n; simp [Finset.mem_Icc]; tauto]

/-- A nonnegative series over a subtype diverges if and only if the partial sums of the
corresponding phase sums tend to infinity. -/
theorem tendsto_phasePartialSum_of_not_summable (A : Set ℕ) (θ : ℝ)
    (h : ¬ Summable (fun n : A ↦ distToNearestInt (θ * (n : ℝ)))) :
    Tendsto (Erdos254.phasePartialSum A θ) atTop atTop := by
  classical
  have hf : ∀ n : ℕ, 0 ≤ A.indicator (fun n : ℕ => distToNearestInt (θ * (n : ℝ))) n :=
    fun n => Set.indicator_nonneg (fun _ _ => distToNearestInt_nonneg _) n
  have hsum : ¬ Summable (A.indicator fun n : ℕ => distToNearestInt (θ * (n : ℝ))) := by
    rwa [← summable_subtype_iff_indicator]
  have hR := (not_summable_iff_tendsto_nat_atTop_of_nonneg hf).mp hsum
  refine tendsto_atTop_mono (fun N => ?_) hR
  simp only [Erdos254.phasePartialSum]
  -- rewrite the indicator sum as a sum over `range N ∩ A`
  rw [show (∑ i ∈ Finset.range N,
        A.indicator (fun n : ℕ => distToNearestInt (θ * (n : ℝ))) i) =
      ∑ i ∈ Finset.range N with i ∈ A, distToNearestInt (θ * (i : ℝ)) from by
    rw [Finset.sum_indicator_eq_sum_filter]]
  -- replace the phase summand by the same function
  rw [show (∑ i ∈ (Finset.Icc 1 N).filter (fun i => i ∈ A),
        Erdos254.nearestIntegerDistance (θ * (i : ℝ))) =
      ∑ i ∈ (Finset.Icc 1 N).filter (fun i => i ∈ A),
        distToNearestInt (θ * (i : ℝ)) from
    Finset.sum_congr rfl fun i _ => (distToNearestInt_eq _).symm]
  -- range N ∩ A ⊆ (Icc 1 N ∩ A) ∪ {0}, and the extra term is zero
  have hsub : (Finset.range N).filter (fun i => i ∈ A) ⊆
      (Finset.Icc 1 N).filter (fun i => i ∈ A) ∪ {0} := by
    intro i hi
    simp only [Finset.mem_filter, Finset.mem_range] at hi
    by_cases h0 : i = 0
    · simp [h0]
    · apply Finset.mem_union_left
      apply Finset.mem_filter.mpr
      constructor
      · exact Finset.mem_Icc.mpr ⟨by omega, by omega⟩
      · exact hi.2
  have h0not : 0 ∉ (Finset.Icc 1 N).filter (fun i => i ∈ A) := by simp
  calc ∑ i ∈ (Finset.range N).filter (fun i => i ∈ A), distToNearestInt (θ * (i : ℝ))
      ≤ ∑ i ∈ (Finset.Icc 1 N).filter (fun i => i ∈ A) ∪ {0},
          distToNearestInt (θ * (i : ℝ)) :=
        Finset.sum_le_sum_of_subset_of_nonneg hsub
          fun i _ _ => distToNearestInt_nonneg _
    _ = ∑ i ∈ (Finset.Icc 1 N).filter (fun i => i ∈ A), distToNearestInt (θ * (i : ℝ)) +
          ∑ i ∈ ({0} : Finset ℕ), distToNearestInt (θ * (i : ℝ)) :=
        Finset.sum_union (by simp [h0not])
    _ = ∑ i ∈ (Finset.Icc 1 N).filter (fun i => i ∈ A), distToNearestInt (θ * (i : ℝ)) := by
        simp [distToNearestInt]

/-! ## The Formal Conjectures statement -/

theorem erdos_254 :
    ∀ (A : Set ℕ),
      (Tendsto (fun x : ℕ ↦ (A ∩ Icc 1 (2 * x)).ncard - (A ∩ Icc 1 x).ncard) atTop atTop) ∧
      (∀ θ : ℝ, 0 < θ → θ < 1 → ¬ Summable (fun n : A ↦ distToNearestInt (θ * (n : ℝ)))) →
        ∀ᶠ m in atTop, IsSumOfDistinct A m := by
  intro A h
  rcases h with ⟨hD, hS⟩
  have hD' : Tendsto (Erdos254.dyadicIncrement A) atTop atTop := by
    unfold Erdos254.dyadicIncrement
    rw [show (fun x : ℕ => Erdos254.countingFunction A (2 * x) -
          Erdos254.countingFunction A x) =
        (fun x : ℕ => (A ∩ Icc 1 (2 * x)).ncard - (A ∩ Icc 1 x).ncard) from by
      funext x
      rw [countingFunction_eq_ncard, countingFunction_eq_ncard]]
    exact hD
  have hS' : ∀ θ : ℝ, θ ∈ Set.Ioo 0 1 →
      Tendsto (Erdos254.phasePartialSum A θ) atTop atTop :=
    fun θ hθ => tendsto_phasePartialSum_of_not_summable A θ (hS θ hθ.1 hθ.2)
  obtain ⟨N, hN⟩ := Erdos254.erdos_254 A hD' hS'
  rw [Filter.eventually_atTop]
  exact ⟨N, fun m hm => hN m hm⟩

end FC254
