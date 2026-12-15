"""Use the same exprcore heads for explicit calls and arithmetic operators.

NumberKind already builds Add, Mul and Pow without evaluating them. In
particular, negation builds Mul(-1, x), so (-x)**2 retains the whole base.
"""

from exprcore_numbers import Add, Expr, Mul, NumberKind, Pow, symbol

__all__ = ["Add", "Integer", "Mul", "Pow", "Symbol"]


def Symbol(name: str, **assumptions: object) -> Expr:
    """Create a number symbol, rejecting assumptions we cannot preserve."""
    if assumptions:
        keys = ", ".join(sorted(assumptions))
        raise NotImplementedError(f"Unsupported Symbol assumptions: {keys}")
    return symbol(name, NumberKind)


def Integer(value: int) -> Expr:
    """Create a literal from a Python int without coercion."""
    if type(value) is not int:
        raise TypeError(f"Integer expects an int, got {type(value).__name__}")
    return NumberKind(value)
