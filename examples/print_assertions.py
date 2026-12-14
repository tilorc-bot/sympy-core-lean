"""Print the operands of SymPy 1.14.0's test_powerbug before and after evaluation.

Run from the repository root with `python -m examples.print_assertions`.
This example targets the proposed APIs in issue #3.
"""

try:
    from exprcore_sympy.conversions import sympy_simplify
    from lean_printer.printer import LeanPrinter
    from runner.runner import run_test
except ModuleNotFoundError as exc:
    if exc.name not in {"exprcore_sympy", "lean_printer", "runner"}:
        raise
    raise SystemExit(
        f"Missing {exc.name}. This example requires the three libraries proposed "
        "in https://github.com/tilorc-bot/sympy-core-lean/issues/3"
    ) from exc


def main() -> None:
    for assertion in run_test("sympy.core.tests.test_arit:test_powerbug"):
        # Share symbol names across all four terms of this assertion.
        printer = LeanPrinter()
        rows = []
        for side, expr in (("LHS", assertion.lhs), ("RHS", assertion.rhs)):
            simplified = sympy_simplify(expr)
            rows.append((side, printer.to_lean(expr), printer.to_lean(simplified)))

        width = max(len("Original"), *(len(original) for _, original, _ in rows))
        print(f"{assertion.location}  {assertion.operator}")
        print(f"     {'Original':<{width}}  Simplified")
        for side, original, simplified in rows:
            print(f"{side}  {original:<{width}}  {simplified}")
        print()


if __name__ == "__main__":
    main()
