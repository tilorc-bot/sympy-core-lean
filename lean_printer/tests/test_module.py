from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from exprcore_numbers import NumberKind, symbol

from lean_printer.module import LeanModule, Source
from lean_printer.printer import LeanPrinter, UnsupportedExpression
from lean_printer.propositions import equivalent, identity

x = symbol("x", NumberKind)
y = symbol("y", NumberKind)
square = Source(
    "https://github.com/sympy/sympy/blob/16fa855354eb7bcabd3fe10993841e03b1382692/"
    "sympy/core/tests/test_arit.py",
    371,
    "assert x**2 == (-x)**2",
)


class TestLeanModule(TestCase):
    def test_identity_and_rewrite_share_a_symbol(self):
        module = LeanModule("Squares")
        module.add(
            identity(x**2, (-x) ** 2),
            equivalent((-x) ** 2, x**2, side="rhs"),
            source=square,
        )
        text = module.render()
        self.assertEqual(text.count('def x := Expr.symbol "x"'), 1)
        self.assertEqual(text.count(square.citation()), 2)
        self.assertIn("def identity_371 : Prop :=", text)
        self.assertIn("def rhs_371 : Prop :=", text)
        self.assertIn("AgreeOn Set.univ (x.pow 2).denote ((-x).pow 2).denote", text)
        self.assertIn(
            "SameDomainOn Set.univ ((-x).pow 2).denote (x.pow 2).denote", text
        )

    def test_reject_partial_assertions(self):
        module = LeanModule("Squares")
        with self.assertRaises(UnsupportedExpression):
            module.add(identity(y, y), equivalent(y, 2 * y), source=square)
        module.add(identity(x**2, (-x) ** 2), source=square)
        self.assertNotIn("def y", module.render())
        with self.assertRaisesRegex(ValueError, "Duplicate proposition"):
            module.add(identity(x, y), source=square)

    def test_empty_module_preserves_previous_file(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "Examples" / "Squares.lean"
            module = LeanModule("Squares")
            module.add(identity(x**2, (-x) ** 2), source=square)
            module.write(path)
            with self.assertRaises(ValueError):
                LeanModule("Squares").write(path)
            self.assertEqual(path.read_text(encoding="utf-8"), module.render())

    def test_preserve_nesting(self):
        render = LeanPrinter().to_lean
        negated = -x
        self.assertEqual(render(-negated), "-(-x)")
        self.assertEqual(render((x**2) ** 3), "(x.pow 2).pow 3")
        self.assertEqual(render(-(x**2)), "-x.pow 2")

    def test_unsupported_expressions(self):
        for expr in (x**0, x**-1, x**y, x + y, x * y):
            with self.subTest(expr=expr), self.assertRaises(UnsupportedExpression):
                LeanPrinter().to_lean(expr)
