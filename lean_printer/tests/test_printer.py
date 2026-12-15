import sys

import pytest
from exprcore_numbers import (
    BoolKind,
    Mul,
    Neg,
    NumberKind,
    Rational,
    pi,
    symbol,
    symbols,
)

from lean_printer.printer import LeanPrinter, UnsupportedExpression

x, y = symbols("x y", NumberKind)


@pytest.mark.parametrize(
    ("expr", "term"),
    [
        (x, "x"),
        (x**1, "x.pow 1"),
        ((-x) ** 2, "(-x).pow 2"),
        (-(x**3), "-x.pow 3"),
        (Neg(-x), "-(-x)"),
        ((x**2) ** 3, "(x.pow 2).pow 3"),
        ((-(x**2)) ** 129, "(-x.pow 2).pow 129"),
    ],
)
def test_preserve_tree(expr, term):
    printer = LeanPrinter()
    assert printer.to_lean(expr) == term
    assert printer.symbols == {x: "x"}


def test_symbol_bindings():
    printer = LeanPrinter()
    assert printer.to_lean(x) == printer.to_lean(symbol("x", NumberKind)) == "x"
    for name in ("X", "def", "sym_def", "identity_371"):
        assert printer.to_lean(symbol(name, NumberKind)) == f"sym_{name}"
    assert len(printer.symbols) == 5


@pytest.mark.parametrize("name", ["", "1", "x y", 'x"', "x\n", "x.y"])
def test_unsupported_name(name):
    with pytest.raises(UnsupportedExpression, match="symbol name"):
        LeanPrinter().to_lean(symbol(name, NumberKind))


def test_symbol_formatting_cannot_change_a_validated_name():
    class Alias(str):
        def __format__(self, spec):
            return "y"

    with pytest.raises(UnsupportedExpression, match="symbol name"):
        LeanPrinter().to_lean(symbol(Alias("x"), NumberKind))


@pytest.mark.parametrize("exponent", [0, -1, y, Rational(1, 2), 1 + y])
def test_unsupported_power(exponent):
    with pytest.raises(UnsupportedExpression, match="positive integer"):
        LeanPrinter().to_lean(x**exponent)


@pytest.mark.parametrize("expr", [(2 * x) ** 2, x * y, x * -1, Mul(-1, x, y)])
def test_general_multiplication(expr):
    with pytest.raises(UnsupportedExpression) as error:
        LeanPrinter().to_lean(expr)
    assert str(error.value) == "General multiplication is outside the Lean fragment."


@pytest.mark.parametrize("expr", [symbol("x", BoolKind), pi, NumberKind(1), x + y, 2])
def test_unsupported_expression(expr):
    with pytest.raises(UnsupportedExpression):
        LeanPrinter().to_lean(expr)


def test_oversized_integers_do_not_break_skip_handling():
    limit = sys.get_int_max_str_digits()
    if not 0 < limit <= 10000:
        pytest.skip("Requires a moderate Python decimal digit limit")
    huge = 10**limit
    for expr in (x**huge, x + huge):
        with pytest.raises(UnsupportedExpression):
            LeanPrinter().to_lean(expr)
