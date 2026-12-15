from typing import NamedTuple

import pytest
from exprcore_numbers import NumberKind, symbols

from lean_printer.module import LeanModule
from lean_printer.printer import UnsupportedExpression
from lean_printer.propositions import equivalent, identity


class Source(NamedTuple):
    url: str
    line: int
    text: str


x, y = symbols("x y", NumberKind)
URL = "https://example.org/revision/test.py"
square = Source(URL, 371, "assert x**2 == (-x)**2")
original = identity(x**2, (-x) ** 2)
rewrite = equivalent((-x) ** 2, x**2, side="rhs")


def test_write_module(tmp_path):
    module = LeanModule("Squares", description="First line.\nSecond line.")
    module.add([original, rewrite], source=square)
    module.skip(Source(URL, 380, "assert (2*x)**2 == (-2*x)**2"), "Unsupported.\nWhy.")
    module.add([identity(y, x)], source=Source(URL, 381, "assert (\ny == x\n)"))
    output = tmp_path / "generated" / "Squares.lean"
    module.write(output)
    expected = f"""import SympyCore

/-!
First line.
Second line.
-/

namespace SympyCore.Squares

def x := Expr.symbol "x"

def y := Expr.symbol "y"

/-- [`assert x**2 == (-x)**2`]({URL}#L371) -/
def identity_371 : Prop :=
  AgreeOn Set.univ (x.pow 2).denote ((-x).pow 2).denote ∧
  SameDomainOn Set.univ (x.pow 2).denote ((-x).pow 2).denote

/-- [`assert x**2 == (-x)**2`]({URL}#L371) -/
def rhs_371 : Prop :=
  AgreeOn Set.univ ((-x).pow 2).denote (x.pow 2).denote ∧
  SameDomainOn Set.univ ((-x).pow 2).denote (x.pow 2).denote

-- Skipped [`assert (2*x)**2 == (-2*x)**2`]({URL}#L380). Unsupported. Why.

/-- [`assert ( y == x )`]({URL}#L381) -/
def identity_381 : Prop :=
  AgreeOn Set.univ (y).denote (x).denote ∧
  SameDomainOn Set.univ (y).denote (x).denote

end SympyCore.Squares
"""
    assert output.read_text(encoding="utf-8") == expected


def test_failed_add_leaves_no_symbols_or_propositions():
    module = LeanModule("Squares")
    with pytest.raises(UnsupportedExpression):
        module.add([identity(y, y), equivalent(y, 2 * y)], source=square)
    with pytest.raises(ValueError, match="Duplicate proposition identity_371"):
        module.add([identity(y, y), original], source=square)
    module.add([original], source=square)
    before = module.render()
    assert "def y" not in before
    with pytest.raises(ValueError, match="Duplicate proposition identity_371"):
        module.add([rewrite, original], source=square)
    assert module.render() == before


def test_no_propositions_preserves_existing_file(tmp_path):
    output = tmp_path / "Squares.lean"
    output.write_text("previous", encoding="utf-8")
    module = LeanModule("Squares")
    module.add([], source=square)
    module.skip(square, reason="Unsupported.")
    with pytest.raises(ValueError, match="No propositions"):
        module.write(output)
    assert output.read_text(encoding="utf-8") == "previous"


@pytest.mark.parametrize("name", ["", "def", "A.B", "A\n", "A B", "1A"])
def test_invalid_module_name(name):
    with pytest.raises(ValueError, match="module name"):
        LeanModule(name)


@pytest.mark.parametrize("delimiter", ["/-", "-/"])
def test_unsafe_comments(delimiter):
    with pytest.raises(ValueError, match="comment"):
        LeanModule("Squares", description=f"Invalid {delimiter} description")
    module = LeanModule("Squares")
    with pytest.raises(ValueError, match="comment"):
        module.add([original], source=Source(URL, 371, f"assert {delimiter}"))
    with pytest.raises(ValueError, match="comment"):
        module.skip(Source(URL + delimiter, 371, square.text), reason="Unsupported.")


@pytest.mark.parametrize("line", [0, -1, True, 1.5, "2"])
def test_invalid_source_line(line):
    with pytest.raises(ValueError, match="line number"):
        LeanModule("Squares").add([original], source=square._replace(line=line))


@pytest.mark.parametrize("url", ["", URL + "\ndef injected"])
def test_invalid_source_url(url):
    with pytest.raises(ValueError, match="citation"):
        LeanModule("Squares").skip(square._replace(url=url), "Why.")
