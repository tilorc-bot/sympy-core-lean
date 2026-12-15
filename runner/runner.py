"""Capture assertions from a pinned, installed SymPy core test."""

import ast
from hashlib import sha256
from importlib.metadata import Distribution, distribution

from exprcore_sympy import Add, Integer, Mul, Pow, Symbol

from .capture import Assertion, UnsupportedTest, capture_function

_MODULE = "sympy.core.tests.test_arit"
_PATH = "sympy/core/tests/test_arit.py"
_VERSION = "1.14.0"
_REVISION = "16fa855354eb7bcabd3fe10993841e03b1382692"
_SHA256 = "4c7e1bf59fec3065a562a894e4caa96392e68736112524c75ad4cd22b62fedf9"
_URL = f"https://github.com/sympy/sympy/blob/{_REVISION}/{_PATH}"

_CONSTRUCTORS = {
    ("sympy.core.add", "Add"): Add,
    ("sympy.core.mul", "Mul"): Mul,
    ("sympy.core.numbers", "Integer"): Integer,
    ("sympy.core.power", "Pow"): Pow,
    ("sympy.core.symbol", "Symbol"): Symbol,
}


def _read_source(sympy: Distribution) -> str:
    if sympy.version != _VERSION:
        raise UnsupportedTest(f"Expected SymPy {_VERSION}, found {sympy.version}")
    data = sympy.locate_file(_PATH).read_bytes()
    if sha256(data).hexdigest() != _SHA256:
        raise UnsupportedTest(f"{_PATH} does not match SymPy revision {_REVISION}")
    return data.decode("utf-8")


def _capture_test(source: str, name: str, url: str) -> list[Assertion]:
    """Resolve explicit constructor imports without running module-level code."""
    seen = set()
    bindings = {}
    function = None

    def record(identifier):
        if identifier in seen or identifier == "*":
            raise UnsupportedTest(f"Ambiguous module binding: {identifier}")
        seen.add(identifier)

    for stmt in ast.parse(source, filename=url).body:
        match stmt:
            case ast.ImportFrom(module, aliases, 0):
                for alias in aliases:
                    local = alias.asname or alias.name
                    record(local)
                    constructor = _CONSTRUCTORS.get((module, alias.name))
                    if constructor is not None:
                        bindings[local] = constructor
            case ast.FunctionDef():
                record(stmt.name)
                if stmt.name == name:
                    function = stmt
            case ast.Assign():
                for node in ast.walk(stmt):
                    if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
                        record(node.id)
            case _:
                raise UnsupportedTest(
                    f"Unsupported module statement at line {stmt.lineno}"
                )

    if function is None:
        raise UnsupportedTest(f"Test {name} not found in {url}")
    captured = capture_function(function, source=source, url=url, bindings=bindings)

    def operand(value):
        # Arithmetic coerces integer arguments, but a whole side can be a bare int.
        return Integer(value) if type(value) is int else value

    return [
        Assertion(operand(a.lhs), a.operator, operand(a.rhs), a.source)
        for a in captured
    ]


def capture_assertions(target: str, *, version: str) -> list[Assertion]:
    """Capture a trusted `module:test_name` as unevaluated exprcore comparisons.

    Only SymPy 1.14.0's test_arit.py is pinned. The selected function must
    fit capture_function's straight-line fragment and use only local values
    and supported constructor imports. No SymPy module is imported here.
    """
    module, _, name = target.partition(":")
    if version != _VERSION or module != _MODULE:
        raise UnsupportedTest(f"No source pin for {module} in SymPy {version}")
    if not name.isidentifier() or not name.startswith("test_"):
        raise UnsupportedTest(f"Expected module:test_name, got {target!r}")
    source = _read_source(distribution("sympy"))
    return _capture_test(source, name, _URL)
