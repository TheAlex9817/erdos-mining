import Verify.Target968
import Verify.Upstream968

/-! pp.all statement probes for the six definitions and the main theorem type,
then the axiom audit, a planted-sorry control, and the statement equality with the
verbatim Formal Conjectures copy. -/

section ppAll

set_option pp.all true

#print OAI.LargePrimeGaps.prime
#print OAI.LargePrimeGaps.largeGapIndices
#print OAI.Problem344.primeAt
#print OAI.Problem344.initialCount
#print OAI.Problem344.lowerAsymptoticDensity
#print OAI.Problem344.ratioIncreaseIndices
#check @OAI.Problem344.large_gaps_and_ratio_density

end ppAll

-- Axiom audit of the main theorem(s).
#print axioms OAI.Problem344.large_gaps_and_ratio_density
#print axioms OAI.Problem344.positive_lower_density_prime_ratio_increases
#print axioms OAI.LargePrimeGaps.main
#print axioms OAI.LargePrimeGaps.siegelWalfisz
#print axioms OAI.LargePrimeGaps.bombieriVinogradov
#print axioms Erdos968.erdos_968

-- Negative control: a planted `sorry` must be reported as `sorryAx`.
theorem planted_sorry : (1 : ℕ) = 1 := by sorry
#print axioms planted_sorry

-- Statement equality: the adapter's theorem type is definitionally equal to the
-- verbatim Formal Conjectures proposition.
example : Erdos968.u = Upstream.Erdos968.u := rfl
example : (0 < {n : ℕ | Erdos968.u n < Erdos968.u (n + 1)}.lowerDensity)
    = (0 < {n : ℕ | Upstream.Erdos968.u n < Upstream.Erdos968.u (n + 1)}.lowerDensity) := rfl
