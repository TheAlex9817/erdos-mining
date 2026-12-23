import Target1150
import Upstream1150

/-- The adapter's theorem is a proof of exactly the upstream (Formal Conjectures)
proposition: the two proof terms have definitionally equal types, which `rfl`
checks by the kernel's definitional equality (with proof irrelevance). -/
example : Erdos1150Target.erdos_1150 = Upstream.erdos_1150 := rfl
