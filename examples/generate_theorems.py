"""Generate Lean proofs for the powers in SymPy 1.14.0's test_powerbug.

With the libraries proposed in #3 and the Lean project from #2 built, run
from the repository root in Bash with `set -o pipefail` enabled:

    python -m examples.generate_theorems | (cd lean && lake env lean --stdin)
"""

import sys

try:
    from exprcore_sympy.conversions import sympy_simplify
    from lean_printer.printer import LeanPrinter
    from runner.runner import run_test
except ModuleNotFoundError as exc:
    if exc.name not in {"exprcore_sympy", "lean_printer", "runner"}:
        raise
    raise SystemExit(
        f"Missing {exc.name}. This example requires the three libraries proposed "
        "in https://github.com/tilorc-bot/sympy-core-lean/issues/3"
    ) from exc

SOURCE = (
    "https://github.com/sympy/sympy/blob/16fa855354eb7bcabd3fe10993841e03b1382692/"
    "sympy/core/tests/test_arit.py"
)

PRELUDE = """import SympyCore
import Mathlib.Tactic.NormNum

open SympyCore

-- SymPy 1.14.0, test_powerbug. Here x ranges over all finite complex values.
def x := Expr.symbol "x"

-- Every expression in this fragment is defined on every assignment.
private theorem of_eval_eq (a b : Expr) (h : ∀ ρ, a.eval ρ = b.eval ρ) :
    AgreeOn Set.univ a.denote b.denote ∧ SameDomainOn Set.univ a.denote b.denote := by
  constructor
  · intro ρ _ _ _
    exact h ρ
  · rfl
"""


def theorem(name: str, left: str, right: str) -> str:
    return f"""theorem {name} :
    AgreeOn Set.univ ({left}).denote ({right}).denote ∧
    SameDomainOn Set.univ ({left}).denote ({right}).denote := by
  apply of_eval_eq
  intro ρ
  norm_num [Expr.eval, neg_pow]
"""


def main() -> None:
    test = "sympy.core.tests.test_arit:test_powerbug"
    sections = [PRELUDE]
    count = 0
    for assertion in run_test(test, version="1.14.0"):
        line = assertion.lineno
        source = f"-- {SOURCE}#L{line}\n-- {assertion.source.strip()}"
        if line == 380:
            reason = "General multiplication is outside the Lean fragment."
            print(f"Skipping test_arit.py:{line}. {reason}", file=sys.stderr)
            sections.append(f"{source}\n-- Skipped. {reason}")
            continue

        lhs, rhs = assertion.lhs, assertion.rhs
        claims = []
        if assertion.operator == "==":
            claims.append(("identity", lhs, rhs))

        # Structural != does not imply pointwise inequality. Check rewrites either way.
        for side, expr in (("lhs", lhs), ("rhs", rhs)):
            simplified = sympy_simplify(expr)
            if expr != simplified:
                claims.append((side, expr, simplified))

        # Share one symbol table across the original and simplified operands.
        render = LeanPrinter().to_lean
        for kind, left, right in claims:
            claim = theorem(f"{kind}_{line}", render(left), render(right))
            sections.append(f"{source}\n{claim}")
            count += 1

    if not count:
        raise SystemExit("No theorems generated for test_powerbug.")
    print("\n".join(sections))


if __name__ == "__main__":
    main()
