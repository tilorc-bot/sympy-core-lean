import sys
from importlib.metadata import Distribution

import pytest

from exprcore_sympy import Integer, Mul, Pow, Symbol
from runner.capture import Assertion, Source, UnsupportedTest
from runner.runner import _capture_test, _read_source, capture_assertions

MODULE = "sympy.core.tests.test_arit"
TARGET = MODULE + ":test_powerbug"
URL = (
    "https://github.com/sympy/sympy/blob/16fa855354eb7bcabd3fe10993841e03b1382692"
    "/sympy/core/tests/test_arit.py"
)


def test_powerbug():
    before = {k: v for k, v in sys.modules.items() if k.split(".")[0] == "sympy"}
    assertions = capture_assertions(TARGET, version="1.14.0")
    assert before == {
        k: v for k, v in sys.modules.items() if k.split(".")[0] == "sympy"
    }
    x = Symbol("x")
    expected = []
    for line, exponent, op in [
        (370, 1, "!="),
        (371, 2, "=="),
        (372, 3, "!="),
        (373, 4, "=="),
        (374, 5, "!="),
        (375, 6, "=="),
        (377, 128, "=="),
        (378, 129, "!="),
    ]:
        expected.append(
            Assertion(
                Pow(x, exponent),
                op,
                Pow(Mul(-1, x), exponent),
                Source(URL, line, f"assert x**{exponent} {op} (-x)**{exponent}"),
            )
        )
    expected.append(
        Assertion(
            Pow(Mul(2, x), 2),
            "==",
            Pow(Mul(-2, x), 2),
            Source(URL, 380, "assert (2*x)**2 == (-2*x)**2"),
        )
    )
    assert assertions == expected


@pytest.mark.parametrize(
    "target,version",
    [
        (TARGET, "1.13.3"),
        ("sympy.core.tests.test_power:test_powerbug", "1.14.0"),
        (MODULE, "1.14.0"),
        (MODULE + ":same_and_same_prec", "1.14.0"),
        (MODULE + ":test_missing", "1.14.0"),
        (MODULE + ":test_bug1", "1.14.0"),  # Uses a module-level variable.
    ],
)
def test_unsupported_target(target, version):
    with pytest.raises(UnsupportedTest):
        capture_assertions(target, version=version)


def test_verify_installed_version_and_file(tmp_path):
    metadata = tmp_path / "sympy.dist-info"
    metadata.mkdir()
    (metadata / "METADATA").write_text("Version: 1.13.3\n")
    with pytest.raises(UnsupportedTest, match="found 1.13.3"):
        _read_source(Distribution.at(metadata))

    (metadata / "METADATA").write_text("Version: 1.14.0\n")
    path = tmp_path / "sympy/core/tests/test_arit.py"
    path.parent.mkdir(parents=True)
    path.write_bytes(b"changed")
    with pytest.raises(UnsupportedTest, match="does not match"):
        _read_source(Distribution.at(metadata))


def test_isolated_bindings_and_integer_operands():
    source = """from sympy.core.symbol import Symbol as S
unused = fail_if_run()
def test_other():
    assert False
def test_selected():
    x = S("x")
    n = -1
    assert n != x
    assert x == 2
"""
    first, second = _capture_test(source, "test_selected", "example")
    assert first.lhs == Integer(-1)
    assert first.rhs == second.lhs == Symbol("x")
    assert second.rhs == Integer(2)


@pytest.mark.parametrize(
    "prefix",
    [
        "from other import Symbol",
        "from sympy.core.symbol import *",
        "from sympy.core.symbol import Symbol\nSymbol = other",
        "from sympy.core.symbol import Symbol\nfrom other import fake as Symbol",
        "from sympy.core.symbol import Symbol\ndef test_selected(): pass",
    ],
)
def test_wrong_or_ambiguous_binding(prefix):
    source = f'{prefix}\ndef test_selected(): assert Symbol("x") == 2'
    with pytest.raises(UnsupportedTest):
        _capture_test(source, "test_selected", "example")
