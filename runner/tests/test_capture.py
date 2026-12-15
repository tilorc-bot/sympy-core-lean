import ast

import pytest

from runner.capture import Assertion, Source, UnsupportedTest, capture_function

URL = "https://example.org/revision/test.py"


def run(source, **bindings):
    function = ast.parse(source).body[-1]
    return capture_function(function, source=source, url=URL, bindings=bindings)


def test_operands_run_once_in_order_without_comparison():
    class Operand:
        def __eq__(self, other):
            pytest.fail("Evaluated ==")

        def __ne__(self, other):
            pytest.fail("Evaluated !=")

    operands = {}

    def make(label):
        assert label not in operands
        operands[label] = Operand()
        return operands[label]

    source = """raise RuntimeError("must not execute the module")

def test_example():
    x = make("x")
    assert make("left") == make("right")  # trailing comment
    assert (
        x != make("last")
    )
"""
    first, second = run(source, make=make)
    assert list(operands) == ["x", "left", "right", "last"]
    assert first.lhs is operands["left"]
    assert first.rhs is operands["right"]
    assert first.operator == "=="
    assert first.source == Source(URL, 5, 'assert make("left") == make("right")')
    assert second.lhs is operands["x"]
    assert second.rhs is operands["last"]
    assert second.operator == "!="
    assert second.source == Source(URL, 6, 'assert (\n        x != make("last")\n    )')


def test_intermediate_assignments():
    class Symbol:
        def __init__(self, name):
            self.name = name

        def __neg__(self):
            return Symbol("-" + self.name)

        def __pow__(self, n):
            return (self.name, n)

        def __rmul__(self, n):
            return (n, self.name)

    source = """def test_example():
    x = Symbol("x")
    square = x**2
    assert square == (-x)**2
    assert 2*x != -2*x
"""
    assert run(source, Symbol=Symbol) == [
        Assertion(
            ("x", 2), "==", ("-x", 2), Source(URL, 4, "assert square == (-x)**2")
        ),
        Assertion((2, "x"), "!=", (-2, "x"), Source(URL, 5, "assert 2*x != -2*x")),
    ]


@pytest.mark.parametrize(
    "statement",
    [
        "assert x",
        "assert x < 2",
        "assert x == 2 == 3",
        "assert x == 2, 'message'",
        "assert (x == 1) != 2",
        "assert x == 2; assert x == 3",
        "if x: assert x == 2",
        "assert (x if x else 1) == 2",
        "y = x or 1",
        "y = x == 1",
        "assert x.method() == 1",
        "assert missing == 2",
        "assert x == 1/2*x",
        "assert x == (1+1)*x",
        "assert x == x*(2**3)",
        "assert x == x + (x if x else 0)",
        "n = 2; assert x == (n*2)*x",
        "assert x == -(-2)*x",
        "assert x == 1.0",
        "_capture = x",
        "make = x",
    ],
)
def test_reject_before_executing_any_part(statement):
    source = f"""def test_example():
    x = make()
    assert x == 1
    {statement}
"""
    with pytest.raises(UnsupportedTest, match="line 4"):
        run(source, make=lambda: pytest.fail("Ran an invalid test"))


@pytest.mark.parametrize(
    "source",
    [
        "def test_example(): x = 1",
        "def test_example(x): assert x == 1",
        "@skip\ndef test_example(): assert 1 == 2",
        "async def test_example(): assert 1 == 2",
    ],
)
def test_reject_unsupported_function(source):
    with pytest.raises(UnsupportedTest):
        run(source)
