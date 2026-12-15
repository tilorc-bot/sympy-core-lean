"""Candidate identities and rewrites over all finite complex assignments."""

from dataclasses import dataclass
from typing import Literal, get_args

from exprcore_numbers import Expr

from .printer import LeanPrinter

_Side = Literal["lhs", "rhs"]
_Label = Literal["identity", "equivalent", _Side]


@dataclass(frozen=True)
class Proposition:
    label: _Label
    left: Expr
    right: Expr

    def __post_init__(self) -> None:
        # The label becomes part of a Lean declaration name.
        if type(self.label) is not str or self.label not in get_args(_Label):
            raise ValueError(f"Invalid proposition label {self.label!r}.")

    def to_lean(self, printer: LeanPrinter) -> str:
        """Require the same domain and equal values throughout that domain."""
        left = printer.to_lean(self.left)
        right = printer.to_lean(self.right)
        terms = f"({left}).denote ({right}).denote"
        return f"AgreeOn Set.univ {terms} ∧\n  SameDomainOn Set.univ {terms}"


def identity(lhs: Expr, rhs: Expr) -> Proposition:
    """Compare the two original operands of an asserted equality."""
    return Proposition("identity", lhs, rhs)


def equivalent(before: Expr, after: Expr, *, side: _Side | None = None) -> Proposition:
    """Compare one expression before and after a rewrite."""
    if side is None:
        return Proposition("equivalent", before, after)
    if side not in get_args(_Side):
        raise ValueError(f"Invalid rewrite side {side!r}.")
    return Proposition(side, before, after)
