"""Check the example against SymPy 1.14.0 and the reviewed Lean output."""

from operator import eq, ne

from exprcore_sympy.conversions import sympy_simplify, to_sympy
from sympy import Symbol
from sympy.core.tests import test_arit

from examples import generate_propositions
from runner.runner import capture_assertions


def test_powerbug_comparisons():
    test_arit.test_powerbug()  # Run the unmodified upstream test too.
    captured = capture_assertions(
        "sympy.core.tests.test_arit:test_powerbug", version="1.14.0"
    )

    # Independent reference operands constructed with ordinary SymPy evaluation.
    x = Symbol("x")
    expected = [(x**n, (-x) ** n) for n in (1, 2, 3, 4, 5, 6, 128, 129)]
    expected.append(((2 * x) ** 2, (-2 * x) ** 2))

    for assertion, operands in zip(captured, expected, strict=True):
        original = (assertion.lhs, assertion.rhs)
        assert tuple(map(to_sympy, original)) == operands
        simplified = tuple(to_sympy(sympy_simplify(e)) for e in original)
        assert simplified == operands
        compare = {"==": eq, "!=": ne}[assertion.operator]
        assert compare(*simplified)


def test_regenerate_propositions(tmp_path, monkeypatch):
    expected = generate_propositions.OUTPUT.read_bytes()
    output = tmp_path / "PowerBugProps.lean"
    monkeypatch.setattr(generate_propositions, "OUTPUT", output)
    generate_propositions.main()
    assert output.read_bytes() == expected
