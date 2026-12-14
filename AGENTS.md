# Working on sympy-core-lean

Read [README.md](README.md) first. Keep the scope within `sympy.core`.
Leave the archived project out of your working context unless the user
explicitly requests a comparison or recovery of a specific result.

## Choosing work

- Start with a mathematical question. State the intended theorem and
  try to break it with a small example before adding infrastructure.
- Use Mathlib definitions and lemmas where they fit. Introduce a new
  abstraction when concrete results show why it is needed.
- Give each interpretation an explicit domain. Distinguish an undefined
  value, an exceptional object and a fact we cannot establish.
- For a rewrite, say whether it preserves the domain as well as the
  value. Include a checked counterexample when dropping a hypothesis
  would make the claim false.
- Keep Python execution details out of the mathematical definitions.
  If an observation about SymPy motivates a theorem, cite the version
  and relevant source or example. Label finite checks as observations.

## Lean and documentation

- Follow Mathlib naming and formatting conventions. Organize files by
  mathematical topic. Keep related definitions, laws and examples easy
  to read together. Give long proofs their own section or file.
- Use a short module docstring to explain the question and declaration
  docstrings to explain conventions, hypotheses and surprising cases.
  Avoid comments that repeat the Lean syntax.
- Keep the README a short introduction. Put mathematical explanations
  beside the Lean they describe. Omit progress logs, coverage ledgers,
  handoff files and per-module Markdown summaries.
- Once Lean code exists, run `lake build` before reporting it complete.
  Leave no `sorry`, `admit` or axioms standing in for proofs. Report
  exactly what the theorems establish and any checks you could not run.
