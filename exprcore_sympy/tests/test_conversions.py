"""Conversion checks against the ordinary constructors in SymPy 1.14.0."""

import exprcore_numbers as numbers
import pytest
import sympy
from hypothesis import given
from hypothesis import strategies as st

from exprcore_sympy import Add, Integer, Mul, Pow, Symbol, conversions


@pytest.mark.parametrize("n", [1, 2, 3, 4, 5, 6, 128, 129])
def test_powerbug(n):
    """https://github.com/sympy/sympy/blob/16fa855354eb7bcabd3fe10993841e03b1382692/sympy/core/tests/test_arit.py#L369-L380"""
    x, sx = Symbol("x"), sympy.Symbol("x")
    assert conversions.to_sympy(x**n) == sx**n
    assert conversions.to_sympy((-x) ** n) == (-sx) ** n
    power = x if n == 1 else x**n
    assert conversions.sympy_simplify(x**n) == power
    assert conversions.sympy_simplify((-x) ** n) == (-power if n % 2 else power)


def test_products_and_powers():
    x, sx = Symbol("x"), sympy.Symbol("x")
    assert conversions.to_sympy(-(x**3)) == -(sx**3)
    assert conversions.sympy_simplify(-(x**3)) == -(x**3)
    assert conversions.sympy_simplify((2 * x) ** 2) == 4 * x**2
    assert conversions.sympy_simplify((-2 * x) ** 2) == 4 * x**2


def test_only_constructor_evaluation():
    x, sx = Symbol("x"), sympy.Symbol("x")
    expr = x * (x + 1) - x**2
    expected = sx * (sx + 1) - sx**2
    assert sympy.simplify(expected) == sx != expected
    assert conversions.sympy_simplify(expr) == conversions.to_exprcore(expected)


def test_preserve_unevaluated_structure_and_argument_order():
    x, y = Symbol("x"), Symbol("y")
    sx, sy = sympy.symbols("x y")
    term = sympy.Mul(sy, sx, 2, evaluate=False)
    power = sympy.Pow(term, 1, evaluate=False)
    result = sympy.Add(sy, power, sympy.Add(sx, sx, evaluate=False), evaluate=False)
    assert conversions.to_exprcore(result) == Add(y, Pow(Mul(y, x, 2), 1), Add(x, x))


@given(st.text(max_size=20), st.integers(-(2**256), 2**256))
def test_exact_atoms(name, n):
    symbol, integer = sympy.Symbol(name), sympy.Integer(n)
    assert conversions.to_exprcore(symbol) == Symbol(name)
    assert conversions.to_sympy(Symbol(name)) == symbol
    assert conversions.to_exprcore(integer) == Integer(n)
    assert conversions.to_sympy(Integer(n)) == integer


@given(st.integers(-8, 8), st.integers(-8, 8), st.integers(1, 5))
def test_polynomial_round_trip(a, b, n):
    x, y = Symbol("x"), Symbol("y")
    sx, sy = sympy.symbols("x y")
    expr = (a * x + b * x + y) ** n
    expected = (a * sx + b * sx + sy) ** n
    assert conversions.to_sympy(expr) == expected
    assert conversions.to_sympy(conversions.to_exprcore(expected)) == expected
    assert conversions.sympy_simplify(expr) == conversions.to_exprcore(expected)


@pytest.mark.parametrize("options", [{"positive": True}, {"commutative": False}])
def test_reject_symbol_assumptions(options):
    with pytest.raises(NotImplementedError, match="Symbol assumptions"):
        conversions.to_exprcore(sympy.Symbol("x") + sympy.Symbol("x", **options))


@pytest.mark.parametrize(
    "expr",
    [
        sympy.Float(2),
        sympy.Rational(1, 2),
        sympy.pi,
        sympy.Dummy("x"),
        sympy.sin(sympy.Symbol("x")),
        True,
        1,
    ],
)
def test_reject_unsupported_sympy_nodes(expr):
    with pytest.raises(TypeError):
        conversions.to_exprcore(expr)


@pytest.mark.parametrize(
    "expr",
    [
        numbers.Rational(1, 2),
        numbers.pi,
        numbers.symbol("x", numbers.BoolKind),
        1,
        False,
    ],
)
def test_reject_unsupported_exprcore_nodes(expr):
    with pytest.raises(TypeError):
        conversions.to_sympy(expr)


@pytest.mark.parametrize("n", [0, -1, Symbol("y"), numbers.Rational(1, 2), Add(1, 1)])
def test_check_exponent_before_evaluation(n):
    with pytest.raises(NotImplementedError, match="positive integer"):
        conversions.to_sympy(0 * Pow(Symbol("x"), n))


@pytest.mark.parametrize(
    "n", [0, -1, sympy.Symbol("y"), sympy.Float(2), sympy.Rational(1, 2)]
)
def test_reject_unsupported_sympy_exponent(n):
    with pytest.raises(NotImplementedError, match="positive integer"):
        conversions.to_exprcore(sympy.Pow(sympy.Symbol("x"), n, evaluate=False))
