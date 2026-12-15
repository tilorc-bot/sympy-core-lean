"""Print exprcore trees in the finite fragment of SympyCore.NumberKind."""

import re

from exprcore_numbers import Expr, Mul, NegativeOne, NumberKind, Pow


class UnsupportedExpression(ValueError):
    """The printer cannot represent this expression in the Lean fragment."""


class LeanPrinter:
    """Share symbol bindings across terms without simplifying their trees."""

    def __init__(self) -> None:
        self.symbols: dict[Expr, str] = {}

    def to_lean(self, expr: Expr) -> str:
        """Render a NumberKind symbol, negation or positive integer power."""
        if not isinstance(expr, Expr) or expr.kind != NumberKind:
            raise UnsupportedExpression("Expected a NumberKind expression.")

        if expr.is_symbol:
            name = expr.name
            # The original name also appears verbatim in a Lean string literal.
            if type(name) is not str or not re.fullmatch(
                r"[A-Za-z][A-Za-z0-9_]*", name
            ):
                raise UnsupportedExpression(f"Unsupported symbol name {name!r}.")
            # Keep x, y, ... short and avoid keywords and generated declaration names.
            identifier = name if re.fullmatch("[a-z]", name) else f"sym_{name}"
            return self.symbols.setdefault(expr, identifier)

        if expr.head == Mul:
            # exprcore's negation macro expands to exactly Mul(-1, arg).
            if len(expr.args) != 2 or expr.args[0] != NegativeOne:
                raise UnsupportedExpression(
                    "General multiplication is outside the Lean fragment."
                )
            arg = self.to_lean(expr.args[1])
            # Two adjacent minus signs would start a Lean line comment.
            return f"-({arg})" if arg.startswith("-") else f"-{arg}"

        if expr.head == Pow:
            base, exponent = expr.args
            n = exponent.value
            if type(n) is not int or n <= 0:
                raise UnsupportedExpression("Expected a positive integer exponent.")
            term = self.to_lean(base)
            if not base.is_symbol:
                term = f"({term})"
            try:
                return f"{term}.pow {n}"
            except ValueError as exc:
                raise UnsupportedExpression(
                    "Exponent exceeds Python's decimal digit limit."
                ) from exc

        raise UnsupportedExpression(
            "No Lean translation for this NumberKind expression."
        )
