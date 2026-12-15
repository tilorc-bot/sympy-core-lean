import PowerBugProps
import Examples.PowerBug
import Mathlib.Tactic.NormNum

open SympyCore SympyCore.PowerBugProps

-- The generated identity is definitionally equal to the handwritten statement.
example : identity_371 := PowerBug.square

private theorem of_eval_eq (a b : Expr) (h : ∀ ρ, a.eval ρ = b.eval ρ) :
    AgreeOn Set.univ a.denote b.denote ∧ SameDomainOn Set.univ a.denote b.denote := by
  constructor
  · intro ρ _ _ _
    exact h ρ
  · rfl

-- All remaining checks reduce to the parity of the exponent.
local macro "check_power" : tactic =>
  `(tactic| (apply of_eval_eq; intro ρ; norm_num [Expr.eval, neg_pow]))

example : lhs_370 := by check_power
example : rhs_370 := by check_power
example : rhs_371 := by check_power
example : rhs_372 := by check_power
example : identity_373 := by check_power
example : rhs_373 := by check_power
example : rhs_374 := by check_power
example : identity_375 := by check_power
example : rhs_375 := by check_power
example : identity_377 := by check_power
example : rhs_377 := by check_power
example : rhs_378 := by check_power
