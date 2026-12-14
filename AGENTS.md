# Instructions for agents

Do not edit `README.md` or `AGENTS.md` unless Tilo explicitly requests a change to that file.

Work only on the assigned task within `sympy.core`. Do not consult the
archived project unless the user explicitly requests it.

Only the top-level agent reads the [delegation instructions](https://github.com/tilorc-bot/sympy-core-lean/issues/1#issuecomment-7710036751), and only when the user requests subagents.

## Establishing intended semantics

- Formalize one meaning for each operation, as intended by SymPy
  maintainers. Do not implement competing interpretations.
- When intent is unclear, cite direct statements by SymPy maintainers.
  Link to the specific issue comment, review or mailing list message
  and identify the author. Code and tests alone cannot establish intent.
- If sources conflict or leave the question open, present the evidence
  to the user and ask for a decision before encoding the disputed rule.

## Lean definitions and proofs

- Check Mathlib for an existing definition before introducing a new one.
  Where Mathlib supplies a default value outside the intended domain,
  guard the operation or require a proof of its domain condition.
- For each rewrite, state its hypotheses and whether it preserves
  definedness as well as values.
- Do not use `sorry`, `admit` or axioms to discharge proof obligations.
  Run `lake build` after changing Lean code.

## Reviewing SymPy tests

- Import the existing definitions unchanged. If a definition is missing
  or disputed, report the gap separately. Never derive a definition
  from the expected result under review.
- Link to the assertion at its exact SymPy revision. Show the assertion,
  its assumptions and the Lean proposition together. Identify any claim
  about expression structure or Python behavior outside the proposition.
- Before reporting a mathematical error as verified, prove the negation
  of the claim or give a Lean-checked counterexample satisfying every
  hypothesis. Cite the Lean revision and theorem. A failed proof or
  inconsistent hypotheses alone do not refute the claim.

## Style and documentation

- Follow Mathlib naming and formatting conventions.
- Put mathematical explanations and source citations in Lean docstrings
  beside the relevant declarations. Label observations about Python
  behavior with the SymPy version and a source link or reproducer.
- Do not create additional Markdown files unless the user requests them.
