# From a SymPy assertion to Lean propositions

The system translates SymPy unit test assertions into Lean propositions,
preserving expressions before and after automatic simplification.

## Data flow

```mermaid
---
config:
  flowchart:
    wrappingWidth: 300
  themeCSS: |
    .filepath { background: #e5e7eb; color: #4b5563; font: 13px monospace; padding: 1px 4px; border-radius: 3px; white-space: nowrap; }
    .node foreignObject { overflow: visible; }
    .sample { position: absolute; left: calc(50% - 429.5px); top: 50%; transform: translateY(-50%); width: 261px; padding: 5px 8px; border-left: 3px solid #5494cf; background: rgba(84,148,207,0.10); font: 15px/1.5 monospace; white-space: pre; text-align: left; }
    .sample.via { left: calc(50% - 719.84px); }
    .sample.end { left: calc(50% - 574.67px); }
    .source { font: 13px monospace; opacity: 0.85; }
    .sample + br { display: none; }
    .gutter { width: 290px; display: inline-block; }
---
flowchart TD
    T(["<span class='sample'><span class='source'>test_arit.py:369, 371</span><br/>x = Symbol('x')<br/>assert x**2 == (-x)**2</span><br/>SymPy test source"])
    T -->|Walk the Python AST<br/>Replace each assert<br/>with a capture call<br/><span class='filepath'>runner/runner.py</span>| A(["<span class='sample'>x = Symbol('x')<br/>capture(x**2, '==', (-x)**2)</span><br/>Rewritten test AST"])
    A -->|Run the rewritten test<br/>with exprcore_sympy<br/>without automatic<br/>simplification<br/><span class='filepath'>runner/</span>| O(["<span class='sample'>LHS  Pow(x, 2)<br/>Op   ==<br/>RHS  Pow(Mul(-1, x), 2)</span><br/>Captured assertion<br/>Original exprcore trees"])
    %% Reserve a margin for the example.
    O ~~~ margin["<span class='gutter'></span>"]:::blank
    classDef blank fill:none,stroke:none
    O -->|to_lean<br/><span class='filepath'>printer.py</span>| L(["<span class='sample'>       LHS       RHS<br/>Lean   x.pow 2   (-x).pow 2<br/>SymPy  x**2      x**2</span><br/>Original Lean terms"])
    O -->|to_sympy<br/><span class='filepath'>conversions.py</span>| S(["Evaluated SymPy expressions"])
    S -->|to_exprcore<br/><span class='filepath'>conversions.py</span>| E(["<span class='sample via'>LHS  Pow(x, 2)<br/>RHS  Pow(x, 2)</span><br/>Simplified exprcore trees"])
    E -->|to_lean<br/><span class='filepath'>printer.py</span>| R(["<span class='sample via'>LHS  x.pow 2<br/>RHS  x.pow 2</span><br/>Simplified Lean terms"])
    L -->|Expr.denote| D(["<span class='sample end'>           LHS  RHS<br/>Original   x²   (−x)²<br/>Simplified x²   x²</span><br/>Meanings of all four terms"])
    R -->|Expr.denote| D
    D -->|AgreeOn ∧ SameDomainOn<br/><span class='filepath'>propositions.py</span>| P(["<span class='sample end'>identity_371<br/>rhs_371</span><br/>Lean propositions"])
    P -->|LeanModule.write<br/><span class='filepath'>module.py</span>| M(["<span class='sample end'><span class='filepath'>PowerBugProps.lean</span></span><br/>Lean module"])
```

## Example

[`generate_propositions.py`](examples/generate_propositions.py) shows how to use
the [proposed APIs](https://github.com/tilorc-bot/sympy-core-lean/issues/3#proposed-python-apis)
to generate a Lean module from [SymPy 1.14.0’s `test_powerbug`](https://github.com/sympy/sympy/blob/16fa855354eb7bcabd3fe10993841e03b1382692/sympy/core/tests/test_arit.py#L369-L371).

For line 371, the [expected output](examples/generated/PowerBugProps.lean)
poses two questions about finite complex values of `x`.

- `identity_371` asks whether the two sides of the original assertion agree.
- `rhs_371` asks whether simplifying the right side preserves its meaning.

In each comparison, the expressions must be defined for the same inputs
and agree on those inputs.
Proofs belong in a separate file so regeneration preserves them.

## Dependencies

Each arrow points from a caller to a library it uses.

```mermaid
---
config:
  flowchart:
    wrappingWidth: 310
  themeCSS: |
    .filepath { background: #e5e7eb; color: #4b5563; font: 14px monospace; padding: 1px 3px; border-radius: 3px; white-space: nowrap; }
---
flowchart TD
    X["<span class='filepath'>examples/generate_propositions.py</span>"] --> R["runner"]
    X --> A["exprcore_sympy"]
    X --> P["lean_printer"]
    R --> A
    A --> E["exprcore"]
    A --> S["SymPy"]
    P --> E
```
