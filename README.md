# sympy-core-lean

The goal is to give SymPy maintainers Lean definitions they can use to
state, prove or refute mathematical claims about `sympy.core`. The
definitions should capture the intended meaning of SymPy expressions
and let proofs use Mathlib directly.

## Try the first example

With Lean's toolchain manager `elan` installed, run `lake build` from
the repository root. This checks the library and the example together.

- [Scalar.lean](SympyCore/Scalar.lean) defines symbols, negation and
  positive integer powers under finite complex assignments.
- [PowerBug.lean](Examples/PowerBug.lean) imports `SympyCore` and examines
  two assertions from SymPy's `test_powerbug`. Start here to see how a
  Python assertion translates into a mathematical claim.

## What counts as a valid simplification?

Consider replacing `x / x` with `1`. In ordinary complex arithmetic
the two expressions agree wherever the quotient is defined. At zero,
the quotient is undefined and the constant still has a value. The
rewrite preserves both value and domain under the assumption `x ≠ 0`.

We want to make that distinction precise. Start with expression trees
and an interpretation that assigns mathematical values to them. Keep
structural equality, agreement on a common domain, and equality of
domains separate. Give assumptions a mathematical meaning and spell
out how exceptional objects such as `nan` and `zoo` are interpreted.

The first test of the design is whether a maintainer can take a claim
from a real SymPy test and express it in Lean without changing the
definitions. Add supporting lemmas when they make that work easier.

## Intended use cases

- **Review a proposed simplification.** Prove when it preserves values
  and definedness, and find counterexamples to weaker hypotheses.
- **Investigate a failing test.** Check the expected result independently
  of the implementation to help decide whether the code or the test
  needs to change.
- **Find mistakes in passing tests.** Search the existing suite for
  incorrect mathematical expectations and give maintainers a
  Lean-checked counterexample for each finding.

Lean checks the translated proposition. Reviewers still need to compare
it with the original assertion. For example, a test may require a
particular expression tree even when several trees have the same value.

## Why start over?

The first attempt, preserved separately as `sympy-core-lean-archive`,
treated coverage of SymPy's Python modules as the measure of progress.
We spent much of the effort modeling constructor branches, dispatch,
caches and exceptions. Related mathematical results ended up scattered
across many files and specialized models. Even a simple question about
a rewrite could require reading through the machinery that produced it.

That work uncovered useful counterexamples, but matching SymPy's
behavior cannot tell us whether a rewrite is mathematically valid.
This version starts from the mathematical question. A reader should
be able to find the law, its assumptions and a reason for each
important restriction in one place.
