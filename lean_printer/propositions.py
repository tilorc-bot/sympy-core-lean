"""Candidate identities and rewrites over all finite complex assignments."""

from dataclasses import dataclass
from typing import Literal

from exprcore_numbers import Expr

from .printer import LeanPrinter


@dataclass(frozen=True)
class Proposition:
    label: Literal["identity", "lhs", "rhs", "equivalent"]
    left: Expr
    right: Expr

    def to_lean(self, printer: LeanPrinter) -> str:
        """Require both agreement on the shared domain and equal domains."""
        a = printer.to_lean(self.left)
        b = printer.to_lean(self.right)
        return (
            f"AgreeOn Set.univ ({a}).denote ({b}).denote ∧\n"
            f"  SameDomainOn Set.univ ({a}).denote ({b}).denote"
        )


def identity(lhs: Expr, rhs: Expr) -> Proposition:
    """Compare the two original operands of an asserted equality."""
    return Proposition("identity", lhs, rhs)


def equivalent(
    before: Expr, after: Expr, *, side: Literal["lhs", "rhs"] | None = None
) -> Proposition:
    """Compare one expression before and after a rewrite."""
    return Proposition(side or "equivalent", before, after)
