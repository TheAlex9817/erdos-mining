import Target184
import Upstream.Erdos184

/-- The adapter's theorem is a proof of exactly the upstream (Formal Conjectures)
proposition: the two proof terms have definitionally equal types, which `rfl`
checks by the kernel's definitional equality (with proof irrelevance). -/
example : Erdos184.erdos_184 = Upstream.erdos_184 := rfl
