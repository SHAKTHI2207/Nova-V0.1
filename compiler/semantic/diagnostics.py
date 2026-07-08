from __future__ import annotations

from dataclasses import dataclass, field

from .errors import SemanticError


@dataclass
class Diagnostic:
    message: str
    line: int | None = None
    column: int | None = None

    def to_error(self) -> SemanticError:
        return SemanticError(self.message, line=self.line, column=self.column)


@dataclass
class Diagnostics:
    errors: list[Diagnostic] = field(default_factory=list)

    def error(self, message: str, *, line: int | None = None, column: int | None = None) -> None:
        self.errors.append(Diagnostic(message, line=line, column=column))

    def raise_if_errors(self) -> None:
        if self.errors:
            first = self.errors[0]
            raise first.to_error()
