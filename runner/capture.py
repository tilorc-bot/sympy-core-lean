"""Capture comparisons from a single trusted test without evaluating equality."""

import ast
from collections.abc import Mapping
from dataclasses import dataclass


@dataclass(frozen=True)
class Source:
    url: str
    line: int
    text: str


@dataclass(frozen=True)
class Assertion:
    lhs: object
    operator: str
    rhs: object
    source: Source


class UnsupportedTest(ValueError):
    """The test is outside the supported straight-line fragment."""


def capture_function(
    function: ast.FunctionDef, *, source: str, url: str, bindings: Mapping[str, object]
) -> list[Assertion]:
    """Run a trusted test body with explicit bindings, ignoring the rest of its module.

    Pass the full source parsed to obtain function and its pinned file URL.
    Bindings must be constructors producing symbolic operands whose arithmetic
    builds trees. This is not a sandbox.
    """
    if (
        not isinstance(function, ast.FunctionDef)
        or function.decorator_list
        or any(ast.iter_child_nodes(function.args))
        or function.returns
        or getattr(function, "type_params", ())
        or "_capture" in bindings
    ):
        raise UnsupportedTest("Expected a plain parameterless test with _capture free")

    symbolic: dict[str, bool] = {}

    def check(expr: ast.expr) -> bool:
        """Validate an operand and report whether it builds a symbolic expression."""
        match expr:
            case ast.Name(name) if name in symbolic:
                return symbolic[name]
            case ast.Constant(value) if type(value) is int:
                return False
            case ast.UnaryOp(ast.USub(), operand):
                if check(operand):
                    return True
                if isinstance(operand, ast.Constant):
                    return False  # Signed integer literal.
                raise UnsupportedTest(f"Native arithmetic at line {expr.lineno}")
            case ast.BinOp(left, ast.Add() | ast.Sub() | ast.Mult() | ast.Pow(), right):
                # Check both operands even if the first one is symbolic.
                lhs, rhs = check(left), check(right)
                if lhs or rhs:
                    return True
                raise UnsupportedTest(f"Native arithmetic at line {expr.lineno}")
            case ast.Call(ast.Name(name), args, []) if name in bindings:
                for arg in args:
                    if not (
                        isinstance(arg, ast.Constant) and isinstance(arg.value, str)
                    ):
                        check(arg)
                return True
            case _:
                raise UnsupportedTest(f"Unsupported expression at line {expr.lineno}")

    body = []
    sources = {}
    for stmt in function.body:
        match stmt:
            case ast.Assign([ast.Name(name)], value) if (
                name not in bindings and name != "_capture"
            ):
                symbolic[name] = check(value)
                body.append(stmt)
            case ast.Assert(
                ast.Compare(lhs, [ast.Eq() | ast.NotEq() as op], [rhs]), None
            ):
                check(lhs)
                check(rhs)
                line = stmt.lineno
                if line in sources:
                    raise UnsupportedTest(f"Multiple assertions at line {line}")
                sources[line] = Source(url, line, ast.get_source_segment(source, stmt))
                operator = "==" if isinstance(op, ast.Eq) else "!="
                call = ast.Call(
                    ast.Name("_capture", ast.Load()),
                    [lhs, ast.Constant(operator), rhs, ast.Constant(line)],
                    [],
                )
                body.append(ast.copy_location(ast.Expr(call), stmt))
            case _:
                raise UnsupportedTest(f"Unsupported statement at line {stmt.lineno}")

    if not sources:
        raise UnsupportedTest("Expected at least one assertion")

    assertions = []

    def capture(lhs, operator, rhs, line):
        assertions.append(Assertion(lhs, operator, rhs, sources[line]))

    module = ast.fix_missing_locations(ast.Module(body, type_ignores=[]))
    exec(  # noqa: S102 - only the validated body of a trusted test
        compile(module, url, "exec"),
        {**bindings, "__builtins__": {}, "_capture": capture},
    )
    return assertions
