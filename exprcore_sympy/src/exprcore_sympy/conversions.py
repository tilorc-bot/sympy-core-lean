"""Convert number expressions using SymPy's ordinary constructor evaluation."""

import sympy
from exprcore_numbers import Expr, NumberKind

from .constructors import Add, Integer, Mul, Pow, Symbol


def to_sympy(expr: Expr) -> sympy.Expr:
    """Evaluate an exprcore tree from the leaves up with SymPy constructors."""
    if not isinstance(expr, Expr):
        raise TypeError(f"Expected an exprcore expression, got {type(expr).__name__}")
    if expr.kind is not NumberKind:
        raise TypeError(f"Unsupported exprcore kind: {expr.kind}")
    if expr.is_symbol:
        return sympy.Symbol(expr.name)
    if expr.is_literal:
        if type(expr.value) is not int:
            raise TypeError(
                f"Unsupported exprcore literal: {type(expr.value).__name__}"
            )
        return sympy.Integer(expr.value)
    if expr.head is Add:
        return sympy.Add(*(to_sympy(arg) for arg in expr.args))
    if expr.head is Mul:
        return sympy.Mul(*(to_sympy(arg) for arg in expr.args))
    if expr.head is Pow:
        base, exponent = expr.args
        if not (
            exponent.is_literal and type(exponent.value) is int and exponent.value > 0
        ):
            raise NotImplementedError("Only positive integer exponents are supported")
        return sympy.Pow(to_sympy(base), sympy.Integer(exponent.value))
    raise TypeError(f"Unsupported exprcore expression: {expr}")


def to_exprcore(sympy_expr: sympy.Expr) -> Expr:
    """Copy the SymPy tree, preserving argument order and unevaluated nodes."""
    if type(sympy_expr) is sympy.Symbol:
        if sympy_expr.assumptions0 != {"commutative": True}:
            raise NotImplementedError(f"Unsupported Symbol assumptions on {sympy_expr}")
        return Symbol(sympy_expr.name)
    if isinstance(sympy_expr, sympy.Integer):
        return Integer(int(sympy_expr))
    if type(sympy_expr) is sympy.Add:
        return Add(*(to_exprcore(arg) for arg in sympy_expr.args))
    if type(sympy_expr) is sympy.Mul:
        return Mul(*(to_exprcore(arg) for arg in sympy_expr.args))
    if type(sympy_expr) is sympy.Pow:
        base, exponent = sympy_expr.args
        if not isinstance(exponent, sympy.Integer) or exponent <= 0:
            raise NotImplementedError("Only positive integer exponents are supported")
        return Pow(to_exprcore(base), Integer(int(exponent)))
    raise TypeError(f"Unsupported SymPy expression: {type(sympy_expr).__name__}")


def sympy_simplify(expr: Expr) -> Expr:
    """Round-trip through SymPy without an additional simplification pass."""
    return to_exprcore(to_sympy(expr))
