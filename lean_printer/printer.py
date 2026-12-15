"""Render the finite NumberKind fragment defined in SympyCore.NumberKind."""

import re

from exprcore_numbers import Expr, Mul, NegativeOne, NumberKind, Pow


class UnsupportedExpression(ValueError):
    """The current Lean definitions cannot represent this expression."""


class LeanPrinter:
    """Collect symbol bindings as expressions are printed."""

    def __init__(self):
        self.symbols: dict[Expr, str] = {}

    def to_lean(self, expr: Expr) -> str:
        if expr.is_symbol and expr.kind == NumberKind:
            name = expr.name
            if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", name):
                raise UnsupportedExpression(f"Unsupported symbol name {name!r}.")
            # Longer names can be Lean keywords or shadow proposition names.
            identifier = name if re.fullmatch("[a-z]", name) else f"sym_{name}"
            return self.symbols.setdefault(expr, identifier)

        if expr.head == Mul:
            if len(expr.args) == 2 and expr.args[0] == NegativeOne:
                arg = self.to_lean(expr.args[1])
                return f"-({arg})" if arg.startswith("-") else f"-{arg}"
            raise UnsupportedExpression(
                "General multiplication is outside the Lean fragment."
            )

        if expr.head == Pow:
            base, exponent = expr.args
            n = exponent.value
            if type(n) is int and n > 0:
                term = self.to_lean(base)
                if not base.is_symbol:
                    term = f"({term})"
                return f"{term}.pow {n}"

        raise UnsupportedExpression(f"No Lean translation for {expr!r}.")
