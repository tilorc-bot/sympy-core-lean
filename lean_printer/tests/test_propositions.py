import pytest
from exprcore_numbers import NumberKind, symbols

from lean_printer.printer import LeanPrinter, UnsupportedExpression
from lean_printer.propositions import Proposition, equivalent, identity

x, y = symbols("x y", NumberKind)


def test_original_equality_and_simplified_rhs():
    printer = LeanPrinter()
    original = identity(x**2, (-x) ** 2)
    rewrite = equivalent((-x) ** 2, x**2, side="rhs")

    assert original.label == "identity"
    assert original.to_lean(printer) == (
        "AgreeOn Set.univ (x.pow 2).denote ((-x).pow 2).denote ∧\n"
        "  SameDomainOn Set.univ (x.pow 2).denote ((-x).pow 2).denote"
    )
    assert rewrite.label == "rhs"
    assert rewrite.to_lean(printer) == (
        "AgreeOn Set.univ ((-x).pow 2).denote (x.pow 2).denote ∧\n"
        "  SameDomainOn Set.univ ((-x).pow 2).denote (x.pow 2).denote"
    )
    assert printer.symbols == {x: "x"}


def test_both_operands_use_the_supplied_printer():
    printer = LeanPrinter()
    identity(x, y).to_lean(printer)
    assert printer.symbols == {x: "x", y: "y"}


def test_rewrite_labels():
    assert equivalent(x**1, x, side="lhs").label == "lhs"
    assert equivalent(x**1, x).label == "equivalent"


@pytest.mark.parametrize("side", ["identity", "equivalent", "", "other"])
def test_invalid_rewrite_side(side):
    with pytest.raises(ValueError, match="side"):
        equivalent(x, y, side=side)


def test_invalid_proposition_label():
    with pytest.raises(ValueError, match="label"):
        Proposition("lhs\n", x, y)


@pytest.mark.parametrize("claim", [identity(2 * x, x), equivalent(x, x**0)])
def test_unsupported_operand(claim):
    with pytest.raises(UnsupportedExpression):
        claim.to_lean(LeanPrinter())
