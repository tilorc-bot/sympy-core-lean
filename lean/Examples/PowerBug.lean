import SympyCore
import Mathlib.Algebra.Ring.Commute
import Mathlib.Tactic.NormNum

namespace SympyCore.PowerBug

/-- SymPy 1.14.0 [`test_powerbug`](https://github.com/sympy/sympy/blob/16fa855354eb7bcabd3fe10993841e03b1382692/sympy/core/tests/test_arit.py#L368-L372)
uses `x = Symbol("x")` without additional assumptions. Here we restrict assignments to
finite complex scalars, including zero. -/
def x := Expr.symbol "x"

/-- SymPy 1.14.0 [`assert x**2 == (-x)**2`](https://github.com/sympy/sympy/blob/16fa855354eb7bcabd3fe10993841e03b1382692/sympy/core/tests/test_arit.py#L371).
The rewrite preserves values and definedness for every finite complex assignment.
Whether SymPy constructs equal [symbolic trees](https://github.com/sympy/sympy/blob/16fa855354eb7bcabd3fe10993841e03b1382692/sympy/core/basic.py#L497-L501)
is a separate question. -/
theorem square :
    AgreeOn Set.univ (x.pow 2).denote ((-x).pow 2).denote ∧
    SameDomainOn Set.univ (x.pow 2).denote ((-x).pow 2).denote := by
  constructor
  · intro ρ _ _ _
    exact (neg_sq (ρ "x")).symm
  · rfl

/-- SymPy 1.14.0 [`assert x**3 != (-x)**3`](https://github.com/sympy/sympy/blob/16fa855354eb7bcabd3fe10993841e03b1382692/sympy/core/tests/test_arit.py#L372)
compares [symbolic trees](https://github.com/sympy/sympy/blob/16fa855354eb7bcabd3fe10993841e03b1382692/sympy/core/basic.py#L539-L548).
Pointwise inequality for all finite complex assignments would be false at zero. -/
theorem cubes_eq_at_zero :
    (x.pow 3).eval (fun _ => 0) = ((-x).pow 3).eval (fun _ => 0) := by
  change (0 : ℂ) ^ 3 = (-0 : ℂ) ^ 3
  rw [neg_zero]

/-- A deliberately false variant of the square identity would equate the cubes
at every finite complex assignment. Both cubes are defined at `x = 1`, where their
values are `1` and `-1`. This refutes the variant, leaving the SymPy test intact. -/
theorem cubes_not_agree :
    ¬ AgreeOn Set.univ (x.pow 3).denote ((-x).pow 3).denote := by
  intro h
  have heq : (1 : ℂ) ^ 3 = (-1 : ℂ) ^ 3 := h (fun _ => 1) (Set.mem_univ _) trivial trivial
  norm_num at heq

end SympyCore.PowerBug
