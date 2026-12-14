import Mathlib.Basic.Complex.Basic
import Mathlib.Data.PFun
import Mathlib.Data.PNat.Defs

/-!
# Finite complex expressions in SymPy's NumberKind

SymPy 1.14.0's [NumberKind](https://github.com/sympy/sympy/blob/16fa855354eb7bcabd3fe10993841e03b1382692/sympy/core/kind.py#L106-L137)
also includes infinities and `nan`. This module covers only finite complex assignments,
negation and positive integer powers.

Mathlib supplies the values and arithmetic (`ℂ`), exponents (`ℕ+`), sets of assignments
(`Set`) and partial functions (`PFun`, written `→.`). We define the expression trees,
their evaluation and the two comparisons of meanings below.
-/

namespace SympyCore

/-- Each symbol receives a finite complex value. Assumptions are sets of assignments,
such as `{ρ : Assignment | ρ "x" ≠ 0}`. Use `Set.univ` for no further restrictions. -/
abbrev Assignment := String → ℂ

/-- Syntax before any simplification. Equality here compares trees.
Positive integer powers exclude both negative exponents and the case `0 ^ 0`. -/
inductive Expr where
  | symbol (name : String)
  | neg (arg : Expr)
  | pow (base : Expr) (exponent : ℕ+)

instance : Neg Expr := ⟨Expr.neg⟩

/-- Interpret each operation in ordinary complex arithmetic. All operations in this
fragment are total. Exceptional objects such as `nan` and `zoo` are outside its syntax. -/
noncomputable def Expr.eval : Expr → Assignment → ℂ
  | .symbol name, ρ => ρ name
  | .neg e, ρ => -e.eval ρ
  | .pow e n, ρ => e.eval ρ ^ (n : ℕ)

/-- View evaluation as a Mathlib partial function so that its domain can be compared
with that of a partial expression. Here `e.denote.Dom` is always `Set.univ`. -/
noncomputable def Expr.denote (e : Expr) : Assignment →. ℂ :=
  PFun.lift e.eval

/-- On the assignments allowed by `s`, the two meanings agree wherever both are defined.
The proofs `hf` and `hg` let us read the corresponding complex values with `PFun.fn`. -/
def AgreeOn (s : Set Assignment) (f g : Assignment →. ℂ) : Prop :=
  ∀ ρ ∈ s, ∀ hf hg, f.fn ρ hf = g.fn ρ hg

/-- The two meanings are defined on exactly the same allowed assignments.
Together with `AgreeOn`, this states preservation of both definedness and values. -/
def SameDomainOn (s : Set Assignment) (f g : Assignment →. ℂ) : Prop :=
  s ∩ f.Dom = s ∩ g.Dom

end SympyCore
