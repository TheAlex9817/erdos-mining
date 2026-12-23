import Target138
import Upstream.Erdos138

/-- The adapter's theorem is a proof of exactly the upstream (Formal Conjectures)
proposition: the two proof terms have definitionally equal types, which `rfl`
checks by the kernel's definitional equality (with proof irrelevance). -/
example : Erdos138Target.erdos_138 = Upstream.erdos_138 := rfl
