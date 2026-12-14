# Instructions for agents

Work only on the assigned task within `sympy.core`. Do not consult the
archived project unless the user explicitly requests it.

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

## Style and documentation

- Follow Mathlib naming and formatting conventions.
- Put mathematical explanations and source citations in Lean docstrings
  beside the relevant declarations. Label observations about Python
  behavior with the SymPy version and a source link or reproducer.
- Do not create additional Markdown files unless the user requests them.
