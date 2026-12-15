from fractions import Fraction

import exprcore_numbers as numbers
import pytest

from exprcore_sympy import Add, Integer, Mul, Pow, Symbol


def test_atoms():
    x = Symbol("x")
    assert x.is_symbol and x.name == "x"
    assert x.kind is numbers.NumberKind
    assert x == Symbol("x")
    assert x != Symbol("y")

    n = Integer(-3)
    assert n.is_literal and n.value == -3
    assert n.kind is numbers.NumberKind


def test_operators_keep_repetitions_and_identities():
    x = Symbol("x")
    assert x + x == Add(x, x) != 2 * x
    assert (x + x).args == (x, x)
    assert x**1 == Pow(x, Integer(1)) != x
    assert (x**1).args == (x, Integer(1))
    assert 2 * x == Mul(Integer(2), x) != x * 2


def test_power_preserves_negated_base():
    x = Symbol("x")
    power = (-x) ** 2
    assert power != x**2
    assert power.head is numbers.Pow
    base, exponent = power.args
    assert exponent == Integer(2)
    assert base.head is numbers.Mul
    assert base.args == (Integer(-1), x)


def test_calls_preserve_nesting_order_and_literals():
    x, y = Symbol("x"), Symbol("y")
    expr = Add(y, Add(x, x), Mul(1, x, 0), Pow(2, 3))
    assert expr.head is numbers.Add
    assert expr.args == (
        y,
        numbers.Add(x, x),
        numbers.Mul(1, x, 0),
        numbers.Pow(2, 3),
    )


def test_assumptions_cannot_be_dropped():
    with pytest.raises(NotImplementedError, match="commutative, positive"):
        Symbol("x", positive=True, commutative=False)


@pytest.mark.parametrize("value", [True, 2.5, "3", Fraction(1, 2)])
def test_integer_rejects_non_ints(value):
    with pytest.raises(TypeError, match="expects an int"):
        Integer(value)
