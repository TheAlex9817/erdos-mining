import Target952

-- Control 1: the axiom printer detects a planted sorry.
theorem planted_sorry : (1:ℕ) = 2 := by sorry
#print axioms planted_sorry
