# Statement match: Erdős #254 (Formal Conjectures vs starfleet)

- FC file: `FormalConjectures/ErdosProblems/254.lean`, local mirror
  `/home/alexis/Documentos/git/General/erdos/survey/fc`, FC commit
  `d4399c9755950c03b62b547218037120d8d73865`, sha256
  `a3899e51dd0e9755812f451c08e06fdb64001839c2bc0c9ff8ebdb03d6f36650`.
  `distToNearestInt` is from `FormalConjecturesForMathlib/Data/Real/NearestInt.lean`
  of the same commit.
- Starfleet source: williamjblair/lean-proofs @
  `4f915a323443bfb1709a6805a013812016dca88a`,
  `starfleet/erdos-254/Research/Statement.lean` + `Research/Basic.lean`
  (`Erdos254.erdos_254`).
- Adapter: `Adapter/FC254.lean`. Compile status: **RC=0** (proves FC proposition with standard axioms propext, Classical.choice, Quot.sound).

## FC proposition (verbatim)

```lean
def IsSumOfDistinct (A : Set ℕ) (n : ℕ) : Prop :=
  ∃ S : Finset ℕ, (S : Set ℕ) ⊆ A ∧ S.sum (fun x ↦ x) = n

theorem erdos_254 :
    ∀ (A : Set ℕ),
      (Tendsto (fun x : ℕ ↦ (A ∩ Icc 1 (2 * x)).ncard - (A ∩ Icc 1 x).ncard) atTop atTop) ∧
      (∀ θ : ℝ, 0 < θ → θ < 1 → ¬ Summable (fun n : A ↦ distToNearestInt (θ * (n : ℝ)))) →
        ∀ᶠ m in atTop, IsSumOfDistinct A m
```

with `distToNearestInt x := |x - round x|` (`open Filter Set`, so `Icc` is
`Set.Icc`).

## Starfleet proposition

`Erdos254.Statement`:

```lean
def Statement : Prop :=
  ∀ A : Set ℕ,
    Tendsto (dyadicIncrement A) (atTop : Filter ℕ) atTop →
    (∀ θ : ℝ, θ ∈ Set.Ioo 0 1 →
      Tendsto (phasePartialSum A θ) atTop atTop) →
    IsComplete A
```

with `countingFunction A x := ((Finset.Icc 1 x).filter (fun n => n ∈ A)).card`,
`dyadicIncrement A x := countingFunction A (2*x) - countingFunction A x`,
`phasePartialSum A θ N := ∑ n ∈ (Finset.Icc 1 N).filter (fun n => n ∈ A), nearestIntegerDistance (θ * n)`,
`nearestIntegerDistance x := min (Int.fract x) (1 - Int.fract x)`,
`IsComplete A := ∃ N₀, ∀ m ≥ N₀, ∃ s : Finset ℕ, ↑s ⊆ A ∧ ∑ n ∈ s, n = m`.

## Bridge (proved in the adapter)

1. `distToNearestInt x = nearestIntegerDistance x`: both equal
   `min (fract x) (1 - fract x)` (`abs_sub_round_eq_min`).
2. `countingFunction A y = (A ∩ Set.Icc 1 y).ncard` for every `y`
   (`Set.ncard_coe_finset`, `Finset.coe_filter`, `Finset.coe_Icc`), hence the
   first hypothesis is literally the FC one.
3. From `¬ Summable (fun n : A => distToNearestInt (θ n))`:
   - `Summable (fun n : A => f n) ↔ Summable (A.indicator f)`
     (`summable_subtype_iff_indicator`);
   - for nonnegative `f`, `¬ Summable f ↔ Tendsto (fun N => ∑ i ∈ range N, f i) atTop atTop`
     (`not_summable_iff_tendsto_nat_atTop_of_nonneg`);
   - `∑ i ∈ range N, A.indicator f i = ∑ i ∈ range N with i ∈ A, f i`
     (`Finset.sum_indicator_eq_sum_filter`) and this is `≤ phasePartialSum A θ N`
     because `range N ∩ A ⊆ Icc 1 N ∩ A` after removing `0` (whose term is `0`)
     and all terms are nonnegative;
   - `tendsto_atTop_mono` then gives `Tendsto (phasePartialSum A θ) atTop atTop`.
4. `IsComplete A ↔ ∀ᶠ m in atTop, IsSumOfDistinct A m`:
   `Filter.eventually_atTop` and `Finset.sum (fun x => x) = ∑ x ∈ S, x`
   are definitional.

## Scope

Both statements have the same two hypotheses and the same conclusion; the
adapter proves the FC proposition from the starfleet theorem. FC's extra API
lemma `not_summable_iff_tendsto_partial_sums` is not needed; the adapter proves
the bridge it encodes directly.
