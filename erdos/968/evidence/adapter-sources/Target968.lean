import OAI.NumberTheory.PrimeGaps.RatioCorollary
import Verify.Density

/-!
# Adapter: Formal Conjectures' `erdos_968` from OpenAI's kernel-checked theorem

Formal Conjectures states Erdős 968 with a 0-based normalised prime
`u n = pₙ₊₁ / (n+1)` and with `Set.lowerDensity`, the liminf of `|S ∩ [0,b)| / b`.
OpenAI's `OAI.Problem344.positive_lower_density_prime_ratio_increases` states it
with a 1-based set `ratioIncreaseIndices` and `lowerAsymptoticDensity`, the supremum
of the eventual lower bounds `initialCount A N / N`.

The bridge below shows that `n` is in FC's set exactly when `n + 1` is in OpenAI's,
that FC's numerator `|S ∩ [0,N)|` is exactly OpenAI's `initialCount` at `N`, and that
a positive supremum of eventual lower bounds forces a positive liminf.
-/

open Filter
open scoped Topology

namespace Erdos968

/-- `u n` is the normalized `n`th prime, defined as `pₙ / (n+1)`. -/
noncomputable def u (n : ℕ) : ℝ :=
  (n.nth Nat.Prime : ℝ) / (n + 1)

namespace bridge

open OAI.Problem344

/-- The 1-based prime of OpenAI's development is the 0-based `Nat.nth Nat.Prime`. -/
lemma primeAt_succ (n : ℕ) : primeAt (n + 1) = n.nth Nat.Prime := by
  simp [primeAt]

lemma u_eq (n : ℕ) : u n = (primeAt (n + 1) : ℝ) / ((n + 1 : ℕ) : ℝ) := by
  simp [u, primeAt]

/-- Membership: FC's index `n` is OpenAI's index `n + 1`. -/
lemma mem_iff (n : ℕ) : n ∈ {n : ℕ | u n < u (n + 1)} ↔ n + 1 ∈ ratioIncreaseIndices := by
  have c1 : ((n + 1 : ℕ) : ℝ) = (n : ℝ) + 1 := by push_cast; ring
  have c2 : ((n + 1 + 1 : ℕ) : ℝ) = (n : ℝ) + 1 + 1 := by push_cast; ring
  simp only [Set.mem_ofPred_eq, ratioIncreaseIndices, u, primeAt, Nat.add_sub_cancel]
  constructor
  · intro h
    exact ⟨Nat.succ_le_succ (Nat.zero_le n), by simpa only [c1, c2] using h⟩
  · intro h
    simpa only [c1, c2] using h.2

/-- Counting: FC's numerator at `N` is OpenAI's `initialCount` at `N`. -/
lemma initialCount_eq (N : ℕ) :
    initialCount ratioIncreaseIndices N
      = ({n : ℕ | u n < u (n + 1)} ∩ Set.Iio N).ncard := by
  classical
  rw [initialCount]
  have hfinset :
      (Finset.Icc 1 N).filter (fun m => m ∈ ratioIncreaseIndices)
        = ((Finset.range N).filter (fun n => n ∈ {n : ℕ | u n < u (n + 1)})).image
            (fun n => n + 1) := by
    ext m
    simp only [Finset.mem_filter, Finset.mem_Icc, Finset.mem_range, Finset.mem_image]
    constructor
    · rintro ⟨⟨hm1, hmN⟩, hmR⟩
      exact ⟨m - 1, ⟨by omega, (mem_iff (m - 1)).2 (by simpa [Nat.sub_add_cancel hm1] using hmR)⟩,
        by omega⟩
    · rintro ⟨n, ⟨hnN, hnS⟩, rfl⟩
      exact ⟨⟨by omega, by omega⟩, (mem_iff n).1 hnS⟩
  rw [hfinset, Finset.card_image_of_injective _ (fun a b h => Nat.succ_injective h)]
  have hset : ({n : ℕ | u n < u (n + 1)} ∩ Set.Iio N)
      = ((Finset.range N).filter (fun n => n ∈ {n : ℕ | u n < u (n + 1)}) : Set ℕ) := by
    ext n
    simp [Finset.mem_range, and_comm]
  rw [hset, Set.ncard_coe_finset]

/-- The FC partial density at `N` is OpenAI's `initialCount N / N`. -/
lemma partialDensity_eq (N : ℕ) :
    ({n : ℕ | u n < u (n + 1)} : Set ℕ).partialDensity Set.univ N
      = (initialCount ratioIncreaseIndices N : ℝ) / (N : ℝ) := by
  rw [initialCount_eq]
  rw [Set.partialDensity]
  simp only [Set.univ_inter, Set.inter_univ]
  rw [Set.ncard_Iio_nat]

lemma partialDensity_le_one (N : ℕ) :
    ({n : ℕ | u n < u (n + 1)} : Set ℕ).partialDensity Set.univ N ≤ 1 := by
  rw [Set.partialDensity]
  simp only [Set.univ_inter, Set.inter_univ]
  rcases Nat.eq_zero_or_pos N with hN | hN
  · simp [hN]
  · have hNpos : (0 : ℝ) < (N : ℝ) := by exact_mod_cast hN
    rw [Set.ncard_Iio_nat, div_le_one hNpos]
    have hle : ({n : ℕ | u n < u (n + 1)} ∩ Set.Iio N).ncard ≤ N := by
      simpa using Set.ncard_le_ncard Set.inter_subset_right (Set.finite_Iio N)
    exact_mod_cast hle

end bridge

/-- Formal Conjectures' `Erdos968.erdos_968`, proved from OpenAI's theorem. -/
theorem erdos_968 : 0 < {n : ℕ | u n < u (n + 1)}.lowerDensity := by
  have hOAI : 0 < OAI.Problem344.lowerAsymptoticDensity OAI.Problem344.ratioIncreaseIndices :=
    OAI.Problem344.positive_lower_density_prime_ratio_increases
  rw [OAI.Problem344.lowerAsymptoticDensity] at hOAI
  have hne : ({d : ℝ | ∃ N0 : ℕ, ∀ N : ℕ, N0 ≤ N →
      d ≤ (OAI.Problem344.initialCount OAI.Problem344.ratioIncreaseIndices N : ℝ) /
        (N : ℝ)}).Nonempty :=
    ⟨0, OAI.Problem344.zero_mem_density_witnesses OAI.Problem344.ratioIncreaseIndices⟩
  have hbdd : BddAbove {d : ℝ | ∃ N0 : ℕ, ∀ N : ℕ, N0 ≤ N →
      d ≤ (OAI.Problem344.initialCount OAI.Problem344.ratioIncreaseIndices N : ℝ) /
        (N : ℝ)} :=
    OAI.Problem344.density_witnesses_bddAbove OAI.Problem344.ratioIncreaseIndices
  obtain ⟨d, hdT, hdpos⟩ := (lt_csSup_iff hbdd hne).1 hOAI
  obtain ⟨N0, hN0⟩ := hdT
  have hlim : d ≤ ({n : ℕ | u n < u (n + 1)} : Set ℕ).lowerDensity := by
    rw [Set.lowerDensity, liminf_eq]
    apply le_csSup
    · refine ⟨1, ?_⟩
      rintro a ha
      obtain ⟨N, hN⟩ := ha.exists
      exact le_trans hN (bridge.partialDensity_le_one N)
    · filter_upwards [eventually_ge_atTop (max N0 1)] with N hN
      have hN0' : N0 ≤ N := le_trans (le_max_left _ _) hN
      have hN1 : 1 ≤ N := le_trans (le_max_right _ _) hN
      have hNpos : (0 : ℝ) < (N : ℝ) := by exact_mod_cast hN1
      rw [bridge.partialDensity_eq]
      exact hN0 N hN0'
  linarith

end Erdos968
