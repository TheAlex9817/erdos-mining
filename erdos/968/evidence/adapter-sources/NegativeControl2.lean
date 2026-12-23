import Verify.Target968

open Erdos968

-- Negative control: the decreasing set is not the increasing set. This must NOT
-- typecheck: `erdos_968` proves the `<` shape, not the `>` shape.
theorem wrong_shape : 0 < {n : ℕ | u n > u (n + 1)}.lowerDensity := erdos_968
