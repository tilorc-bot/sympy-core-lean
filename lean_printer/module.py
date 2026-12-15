"""Write named propositions to an importable SympyCore module."""

import re
from pathlib import Path
from typing import Protocol

from exprcore_numbers import Expr

from .printer import LeanPrinter
from .propositions import Proposition


class _Source(Protocol):
    """The assertion and its location in a pinned source file."""

    @property
    def url(self) -> str: ...

    @property
    def line(self) -> int: ...

    @property
    def text(self) -> str: ...


def _comment_text(text: str) -> str:
    if type(text) is not str or "/-" in text or "-/" in text:
        raise ValueError("Unsafe Lean comment text.")
    return text


def _citation(source: _Source) -> tuple[int, str]:
    line = source.line
    if type(line) is not int or line < 1:
        raise ValueError("Expected a positive source line number.")
    url = source.url
    text = " ".join(source.text.strip().splitlines())
    link = f"[`{text}`]({url}#L{line})"
    if not url.strip() or not text or len(link.splitlines()) != 1:
        raise ValueError("Expected a single-line source citation.")
    return line, _comment_text(link)


class LeanModule:
    """Collect assertions in order and declare shared symbols before their uses."""

    def __init__(self, name: str, description: str = "") -> None:
        if type(name) is not str or not re.fullmatch(r"[A-Z][A-Za-z0-9_]*", name):
            raise ValueError(f"Invalid module name {name!r}.")
        self._namespace = f"SympyCore.{name}"
        self._description = _comment_text(description)
        self._symbols: dict[Expr, str] = {}
        self._names: set[str] = set()
        self._blocks: list[str] = []

    def add(self, propositions: list[Proposition], *, source: _Source) -> None:
        """Add all propositions for an assertion or leave the module unchanged."""
        line, citation = _citation(source)
        printer = LeanPrinter()
        pending = {}
        for proposition in propositions:
            name = f"{proposition.label}_{line}"
            if name in self._names or name in pending:
                raise ValueError(f"Duplicate proposition {name}.")
            body = proposition.to_lean(printer)
            pending[name] = f"/-- {citation} -/\ndef {name} : Prop :=\n  {body}"

        self._symbols.update(printer.symbols)
        self._names.update(pending)
        self._blocks.extend(pending.values())

    def skip(self, source: _Source, reason: str) -> None:
        """Record a skipped assertion without introducing a declaration."""
        _, citation = _citation(source)
        reason = " ".join(reason.splitlines())
        self._blocks.append(f"-- Skipped {citation}. {reason}")

    def render(self) -> str:
        if not self._names:
            raise ValueError("No propositions to write.")
        blocks = ["import SympyCore"]
        if self._description:
            blocks.append(f"/-!\n{self._description}\n-/")
        blocks.append(f"namespace {self._namespace}")
        for symbol, identifier in self._symbols.items():
            blocks.append(f'def {identifier} := Expr.symbol "{symbol.name}"')
        blocks.extend(self._blocks)
        blocks.append(f"end {self._namespace}")
        return "\n\n".join(blocks) + "\n"

    def write(self, path: str | Path) -> None:
        text = self.render()
        output = Path(path)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(text, encoding="utf-8")
