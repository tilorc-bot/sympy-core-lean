"""Write named propositions to an importable SympyCore module."""

import re
from dataclasses import dataclass
from pathlib import Path

from exprcore_numbers import Expr

from .printer import LeanPrinter
from .propositions import Proposition


@dataclass(frozen=True)
class Source:
    url: str
    line: int
    assertion: str

    def citation(self) -> str:
        text = f"[`{self.assertion.strip()}`]({self.url}#L{self.line})"
        if self.line < 1 or len(text.splitlines()) != 1 or "/-" in text or "-/" in text:
            raise ValueError(
                "Expected a positive line number and a single Lean-safe citation."
            )
        return text


class LeanModule:
    def __init__(self, name: str, description: str = ""):
        if not re.fullmatch(r"[A-Z][A-Za-z0-9_]*", name):
            raise ValueError(f"Invalid module name {name!r}")
        self.name = name
        self.description = description
        self._symbols: dict[Expr, str] = {}
        self._names: set[str] = set()
        self._blocks: list[str] = []

    def add(self, *claims: Proposition, source: Source) -> None:
        """Add the claims for one assertion together or leave the module unchanged."""
        printer = LeanPrinter()
        pending = {}
        for claim in claims:
            name = f"{claim.label}_{source.line}"
            if name in self._names or name in pending:
                raise ValueError(f"Duplicate proposition {name}")
            body = claim.to_lean(printer)
            pending[name] = (
                f"/-- {source.citation()} -/\ndef {name} : Prop :=\n  {body}"
            )
        self._symbols.update(printer.symbols)
        self._names.update(pending)
        self._blocks.extend(pending.values())

    def skip(self, source: Source, reason: str) -> None:
        reason = " ".join(reason.splitlines())
        self._blocks.append(f"-- Skipped {source.citation()}. {reason}")

    def render(self) -> str:
        if not self._names:
            raise ValueError("No propositions to write.")
        blocks = ["import SympyCore"]
        if self.description:
            blocks.append(f"/-!\n{self.description}\n-/")
        blocks.append(f"namespace SympyCore.{self.name}")
        for symbol, identifier in self._symbols.items():
            blocks.append(f'def {identifier} := Expr.symbol "{symbol.name}"')
        blocks.extend(self._blocks)
        blocks.append(f"end SympyCore.{self.name}")
        return "\n\n".join(blocks) + "\n"

    def write(self, path: str | Path) -> None:
        text = self.render()
        output = Path(path)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(text, encoding="utf-8")
