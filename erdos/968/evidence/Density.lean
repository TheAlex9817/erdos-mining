import Mathlib

/-!
# Formal Conjectures' density definitions, copied verbatim

`Set.partialDensity` and `Set.lowerDensity` below are copied verbatim from
`FormalConjecturesForMathlib/Data/Set/Density.lean` of google-deepmind/formal-conjectures
at commit 90d18f666eb98adec4eee4d12f1d37e30b4eb204 (20 Oct 2026), the commit the problem
page's write-up pins. Only the two definitions needed by Erdős 968 are copied; the lemmas
and the rest of that file are omitted.
-/

open Filter

open scoped Topology

namespace Set

/--
Given a set `S` and an element `b` in an order `β`, where all intervals bounded above are finite,
we define the partial density of `S` (relative to a set `A`) to be the proportion of elements in
`{x ∈ A | x < b}` that lie in `S ∩ A`.

This definition was inspired from https://github.com/b-mehta/unit-fractions
-/
@[inline]
noncomputable abbrev partialDensity {β : Type*} [Preorder β] [LocallyFiniteOrderBot β]
    (S : Set β) (A : Set β := Set.univ) (b : β) : ℝ :=
  ((S ∩ A) ∩ Iio b).ncard / (A ∩ Iio b).ncard

/--
Given a set `S` in an order `β`, where all intervals bounded above are finite, we define the lower
density of `S` (relative to a set `A`) to be the liminf of the partial densities of `S`
(relative to `A`) for `b → ∞`.
-/
noncomputable def lowerDensity {β : Type*} [Preorder β] [LocallyFiniteOrderBot β]
    (S : Set β) (A : Set β := Set.univ) : ℝ :=
  atTop.liminf fun (b : β) ↦ S.partialDensity A b

end Set
