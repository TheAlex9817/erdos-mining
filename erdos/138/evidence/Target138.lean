/-
The exact Formal Conjectures proposition `erdos_138`, proved from the
kernel-checked OpenAI theorem `OAI.QuantitativeVanDerWaerden.kthRoot_tendsto`
through the set bridge in `Bridge138`.
-/
import OAI.Combinatorics.ProgressionColoring.Main
import Bridge138

namespace Erdos138Target

open Nat Filter

/-- The exact Formal Conjectures proposition `erdos_138`:
`atTop.Tendsto (fun k => (W k : ℝ)^(1/(k : ℝ))) atTop` where `W` is the
Formal Conjectures van der Waerden number. -/
theorem erdos_138 :
    atTop.Tendsto (fun k => (Erdos138.W k : ℝ) ^ (1 / (k : ℝ))) atTop := by
  have hbase : atTop.Tendsto
      (fun k : ℕ => (OAI.QuantitativeVanDerWaerden.W 2 k : ℝ) ^ (1 / (k : ℝ))) atTop :=
    OAI.QuantitativeVanDerWaerden.kthRoot_tendsto (r := 2) (by norm_num)
  refine Filter.tendsto_atTop_mono' _ ?_ hbase
  obtain ⟨K, hK⟩ := OAI.QuantitativeVanDerWaerden.uniform_lower_bound
  filter_upwards [Filter.eventually_ge_atTop (max K 1)] with k hk
  have hk1 : 1 ≤ k := le_trans (le_max_right _ _) hk
  have hkK : K ≤ k := le_trans (le_max_left _ _) hk
  have hTne : ({N : ℕ | 0 < N ∧ OAI.QuantitativeVanDerWaerden.IsRamsey (Fin 2) k N}).Nonempty := by
    have hpos : (0 : ℝ) < (OAI.QuantitativeVanDerWaerden.W 2 k : ℝ) :=
      lt_of_le_of_lt (Real.rpow_nonneg (Nat.cast_nonneg k) _) (hK k hkK 2 (by norm_num))
    by_contra h
    rw [Set.not_nonempty_iff_eq_empty] at h
    have : OAI.QuantitativeVanDerWaerden.W 2 k = 0 := by
      simp [OAI.QuantitativeVanDerWaerden.W, h]
    rw [this] at hpos
    simp at hpos
  have hSne : (Erdos138.monoAP_guarantee_set 2 k).Nonempty :=
    hTne.mono (Erdos138.oai_set_subset_monoAP_guarantee_set k hk1)
  have hle : OAI.QuantitativeVanDerWaerden.W 2 k ≤ Erdos138.W k :=
    csInf_le_csInf' hSne (Erdos138.monoAP_guarantee_set_subset k hk1)
  have hcast : (OAI.QuantitativeVanDerWaerden.W 2 k : ℝ) ≤ (Erdos138.W k : ℝ) := by
    exact_mod_cast hle
  have hkR : (0 : ℝ) ≤ 1 / (k : ℝ) := by
    have : (0 : ℝ) < k := by exact_mod_cast lt_of_lt_of_le Nat.zero_lt_one hk1
    positivity
  exact Real.rpow_le_rpow (Nat.cast_nonneg _) hcast hkR

end Erdos138Target
