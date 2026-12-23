/-
Verbatim reference copy of the Formal Conjectures 952 proposition
(FormalConjectures/ErdosProblems/952.lean, Google DeepMind, Apache-2.0), with
its proof left as `sorry`. Used only to compare the pp.all statement of the
adapter `Erdos952.erdos_952` against the official statement.
-/
import Mathlib

namespace Erdos952Ref

theorem erdos_952 :
  ¬ ∃ (x : ℕ → GaussianInt) (C : ℤ),
    Function.Injective x ∧
      ∀ n, Prime (x n) ∧ (x (n + 1) - x n).norm < C := by
  sorry

end Erdos952Ref
