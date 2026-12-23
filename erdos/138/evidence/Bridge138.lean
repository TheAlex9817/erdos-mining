/-
Bridge between the Formal Conjectures van der Waerden number and the one
formalized in the OpenAI development (openai/math, cited commit adc7f124).

The definitions in the section "Formal Conjectures definitions, copied
verbatim" are copied verbatim from google-deepmind/formal-conjectures at
commit eb3ec81 (FormalConjectures/ErdosProblems/138.lean and
FormalConjecturesForMathlib/Combinatorics/AP/Basic.lean, Apache-2.0), so the
target statement is the official one and not a paraphrase.
-/
import OAI.Combinatorics.ProgressionColoring.Model

/-! ## Formal Conjectures definitions, copied verbatim -/

variable {α : Type*} [AddCommMonoid α]

/-- `Set.IsAPOfLengthWith`, copied verbatim from
`FormalConjecturesForMathlib/Combinatorics/AP/Basic.lean`. -/
def Set.IsAPOfLengthWith (s : Set α) (l : ℕ∞) (a d : α) : Prop :=
  ENat.card s = l ∧ s = {a + n • d | (n : ℕ) (_ : n < l)}

/-- `Set.IsAPOfLength`, copied verbatim from the same file. -/
def Set.IsAPOfLength (s : Set α) (l : ℕ∞) : Prop :=
  ∃ a d : α, s.IsAPOfLengthWith l a d

/-- `ContainsMonoAPofLength`, copied verbatim from the same file. -/
def ContainsMonoAPofLength {κ : Type} [Finite κ] {M : Set α}
    (coloring : M → κ) (k : ℕ) : Prop :=
  ∃ c : κ, ∃ ap : Set M, ((·.1) '' ap).IsAPOfLength k ∧
    ∀ m ∈ ap, coloring m = c

namespace Erdos138

open Nat Filter

/-- `monoAP_guarantee_set`, copied verbatim from
`FormalConjectures/ErdosProblems/138.lean`. -/
def monoAP_guarantee_set (r k : ℕ) : Set ℕ :=
  { N | ∀ coloring : Finset.Icc 1 N → Fin r, ContainsMonoAPofLength coloring k}

/-- `monoAPNumber`, copied verbatim from the same file. -/
noncomputable def monoAPNumber (r k : ℕ) : ℕ := sInf (monoAP_guarantee_set r k)

/-- `W`, copied verbatim from the same file. -/
noncomputable abbrev W : ℕ → ℕ := monoAPNumber 2

/-! ## The two set inclusions -/

open OAI.QuantitativeVanDerWaerden

/-- The Formal Conjectures guarantee set is contained in the OpenAI Ramsey set
(for `k ≥ 1`): a monochromatic-progression guarantee for colorings of
`{1, …, N}` is exactly a Ramsey property for colorings of `{0, …, N-1}`. -/
theorem monoAP_guarantee_set_subset (k : ℕ) (hk : 1 ≤ k) :
    monoAP_guarantee_set 2 k ⊆ {N : ℕ | 0 < N ∧ IsRamsey (Fin 2) k N} := by
  intro N hN
  constructor
  · rcases Nat.eq_zero_or_pos N with h0 | hpos
    · exfalso
      subst h0
      have hcol : ↥(Finset.Icc 1 0) → Fin 2 := fun x => False.elim (by
        have h1 : 1 ≤ x.1 := (Finset.mem_Icc.mp x.2).1
        have h2 : x.1 ≤ 0 := (Finset.mem_Icc.mp x.2).2
        omega)
      obtain ⟨c, ap, hAP, -⟩ := hN hcol
      obtain ⟨a, d, hcard, hset⟩ := hAP
      have himg : (fun m : ↥(Finset.Icc 1 0) => m.1) '' ap = ∅ := by
        rw [← Set.subset_empty_iff]
        rintro x ⟨m, -, rfl⟩
        have h2 : m.1 ≤ 0 := (Finset.mem_Icc.mp m.2).2
        have h1 : 1 ≤ m.1 := (Finset.mem_Icc.mp m.2).1
        omega
      have hap : ap = ∅ := Set.image_eq_empty.mp himg
      rw [hap] at hcard
      simp at hcard
      have hk0 : k = 0 := by exact_mod_cast hcard.symm
      omega
    · exact hpos
  · intro c
    let col : ↥(Finset.Icc 1 N) → Fin 2 := fun m => c (m.1 - 1)
    obtain ⟨cc, ap, hAP, hmono⟩ := hN col
    obtain ⟨a, d, hcard, hset⟩ := hAP
    have hmemj (j : ℕ) (hj : j < k) : ∃ m ∈ ap, (↑m : ℕ) = a + j * d :=
      (Set.mem_image _ _ _).mp
        ((Set.ext_iff.mp hset (a + j * d)).mpr ⟨j, by exact_mod_cast hj, by simp⟩)
    have hbounds (j : ℕ) (hj : j < k) : 1 ≤ a + j * d ∧ a + j * d ≤ N := by
      obtain ⟨m, -, hm⟩ := hmemj j hj
      rw [← hm]
      exact Finset.mem_Icc.mp m.2
    have hval (j : ℕ) (hj : j < k) : c (a + j * d - 1) = cc := by
      obtain ⟨m, hm, hm'⟩ := hmemj j hj
      rw [← hm']
      exact hmono m hm
    rcases eq_or_lt_of_le hk with hk1 | hk2
    · -- k = 1: any positive step works
      subst hk1
      refine ⟨a - 1, 1, by norm_num, ?_, ?_⟩
      · have h1 := (hbounds 0 (by norm_num)).1
        have h2 := (hbounds 0 (by norm_num)).2
        omega
      · intro j hj
        have : j = 0 := by omega
        subst this
        simp
    · -- k ≥ 2: the Formal Conjectures step is nonzero
      have hd : 0 < d := by
        rcases Nat.eq_zero_or_pos d with h0 | h
        · exfalso
          subst h0
          have hsub : (fun m : ↥(Finset.Icc 1 N) => (↑m : ℕ)) '' ap ⊆ {a} := by
            rintro x ⟨m, hm, rfl⟩
            obtain ⟨n, -, hn⟩ := (Set.ext_iff.mp hset (↑m)).mp ⟨m, hm, rfl⟩
            simpa using hn.symm
          have hle1 : ENat.card ↑((fun m : ↥(Finset.Icc 1 N) => (↑m : ℕ)) '' ap) ≤ 1 := by
            have hmono' := Set.encard_le_encard hsub
            have h1 : ({a} : Set ℕ).encard = 1 := Set.encard_singleton a
            calc ENat.card ↑((fun m : ↥(Finset.Icc 1 N) => (↑m : ℕ)) '' ap)
                = ((fun m : ↥(Finset.Icc 1 N) => (↑m : ℕ)) '' ap).encard := rfl
              _ ≤ ({a} : Set ℕ).encard := hmono'
              _ = 1 := h1
          have hk1' : (k : ℕ∞) ≤ 1 := by
            rw [← hcard]
            exact hle1
          have : k ≤ 1 := by exact_mod_cast hk1'
          omega
        · exact h
      refine ⟨a - 1, d, hd, ?_, ?_⟩
      · have h1 := (hbounds 0 (by omega)).1
        have hlast := (hbounds (k - 1) (by omega)).2
        omega
      · intro j hj
        have hjv := hval j hj
        have h0v := hval 0 (by omega)
        have h1 := (hbounds 0 (by omega)).1
        have e1 : a - 1 + j * d = a + j * d - 1 := by omega
        have e0 : a - 1 = a + 0 * d - 1 := by omega
        rw [e1, hjv, e0, h0v]

/-- The OpenAI Ramsey set is contained in the Formal Conjectures guarantee set
(for `k ≥ 1`): a monochromatic progression in `{0, …, N-1}` of nonzero step is
one in `{1, …, N}`. -/
theorem oai_set_subset_monoAP_guarantee_set (k : ℕ) (hk : 1 ≤ k) :
    {N : ℕ | 0 < N ∧ IsRamsey (Fin 2) k N} ⊆ monoAP_guarantee_set 2 k := by
  rintro N ⟨hN, hram⟩ coloring
  classical
  let c : ℕ → Fin 2 :=
    fun n => if h : n + 1 ∈ Finset.Icc 1 N then coloring ⟨n + 1, h⟩ else 0
  obtain ⟨a, d, hd, hbound, hmono⟩ := hram c
  have haN : a + 1 ∈ Finset.Icc 1 N := by
    have : a < N := by omega
    exact Finset.mem_Icc.mpr ⟨by omega, by omega⟩
  refine ⟨coloring ⟨a + 1, haN⟩,
    {m : ↥(Finset.Icc 1 N) | ∃ j, j < k ∧ (↑m : ℕ) = a + 1 + j * d}, ?_, ?_⟩
  · have himg : (fun m : ↥(Finset.Icc 1 N) => (↑m : ℕ)) ''
        {m : ↥(Finset.Icc 1 N) | ∃ j, j < k ∧ (↑m : ℕ) = a + 1 + j * d}
        = {a + 1 + n • d | (n : ℕ) (_ : n < (k : ℕ∞))} := by
      ext x
      constructor
      · rintro ⟨m, ⟨j, hj, hm⟩, hm2⟩
        rw [← hm2]
        exact ⟨j, by exact_mod_cast hj, by show a + 1 + j • d = (↑m : ℕ); rw [nsmul_eq_mul, hm]; simp⟩
      · rintro ⟨n, hn, rfl⟩
        have hn' : n < k := by exact_mod_cast hn
        have hle : a + 1 + n * d ≤ N := by
          have hnk : n ≤ k - 1 := by omega
          have : n * d ≤ (k - 1) * d := Nat.mul_le_mul_right d hnk
          omega
        exact ⟨⟨a + 1 + n * d, Finset.mem_Icc.mpr ⟨by omega, hle⟩⟩, ⟨n, hn', rfl⟩, rfl⟩
    have hinj : Set.InjOn (fun n : ℕ => a + 1 + n * d) {n | n < k} := by
      intro x _ y _ hxy
      rcases lt_trichotomy x y with h | h | h
      · have hlt : (fun n : ℕ => a + 1 + n * d) x < (fun n : ℕ => a + 1 + n * d) y :=
          Nat.add_lt_add_left (Nat.mul_lt_mul_of_pos_right h hd) (a + 1)
        exact absurd hxy hlt.ne
      · exact h
      · have hlt : (fun n : ℕ => a + 1 + n * d) y < (fun n : ℕ => a + 1 + n * d) x :=
          Nat.add_lt_add_left (Nat.mul_lt_mul_of_pos_right h hd) (a + 1)
        exact absurd hxy.symm hlt.ne
    have hcardimg : ENat.card ↑((fun m : ↥(Finset.Icc 1 N) => (↑m : ℕ)) ''
        {m : ↥(Finset.Icc 1 N) | ∃ j, j < k ∧ (↑m : ℕ) = a + 1 + j * d}) = (k : ℕ∞) := by
      show ((fun m : ↥(Finset.Icc 1 N) => (↑m : ℕ)) ''
        {m : ↥(Finset.Icc 1 N) | ∃ j, j < k ∧ (↑m : ℕ) = a + 1 + j * d}).encard = (k : ℕ∞)
      rw [himg]
      have hset : {a + 1 + n • d | (n : ℕ) (_ : n < (k : ℕ∞))}
          = (fun n : ℕ => a + 1 + n * d) '' {n | n < k} := by
        ext x
        constructor
        · rintro ⟨n, hn, rfl⟩
          exact ⟨n, by exact_mod_cast hn, by simp⟩
        · rintro ⟨n, hn, rfl⟩
          exact ⟨n, by exact_mod_cast hn, by simp⟩
      rw [hset]
      show ((fun n : ℕ => a + 1 + n * d) '' {n | n < k}).encard = (k : ℕ∞)
      rw [hinj.encard_image, Set.Nat.encard_range]
    exact ⟨a + 1, d, hcardimg, himg⟩
  · rintro m ⟨j, hj, hm⟩
    have hmemj : a + j * d + 1 ∈ Finset.Icc 1 N := by
      have hjk : j ≤ k - 1 := by omega
      have : j * d ≤ (k - 1) * d := Nat.mul_le_mul_right d hjk
      have := hbound
      exact Finset.mem_Icc.mpr ⟨by omega, by omega⟩
    have hc1 : c (a + j * d) = coloring ⟨a + j * d + 1, hmemj⟩ := by
      simp only [c]
      rw [dif_pos hmemj]
    have hc0 : c a = coloring ⟨a + 1, haN⟩ := by
      simp only [c]
      rw [dif_pos haN]
    have hm' : m = ⟨a + j * d + 1, hmemj⟩ := by
      apply Subtype.ext
      show (↑m : ℕ) = a + j * d + 1
      rw [hm]
      omega
    rw [hm', ← hc1, ← hc0]
    exact hmono j hj

end Erdos138
