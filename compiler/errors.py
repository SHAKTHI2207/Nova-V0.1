from __future__ import annotations

from dataclasses import dataclass


@dataclass
class NovaError(Exception):
    message: str
    line: int | None = None
    column: int | None = None
    source: str | None = None
    suggestion: str | None = None
    example: str | None = None
    category: str = "Nova Error"

    def __post_init__(self) -> None:
        Exception.__init__(self, self.message)

    def format(self) -> str:
        parts = [self.category, "", self.message]

        if self.source:
            parts.extend(["", f"  {self.source}"])
            if self.column is not None:
                caret_column = max(self.column, 1)
                caret_width = self._caret_width()
                parts.append(f"  {' ' * (caret_column - 1)}{'^' * caret_width}")

        if self.suggestion:
            parts.extend(["", "Suggestion:", f"  {self.suggestion}"])

        if self.example:
            parts.extend(["", "Example:", f"  {self.example}"])

        return "\n".join(parts)

    def _caret_width(self) -> int:
        if self.source is None or self.column is None:
            return 1
        index = max(self.column - 1, 0)
        tail = self.source[index:]
        token = tail.split(maxsplit=1)[0] if tail.strip() else ""
        return max(len(token), 1)

    def __str__(self) -> str:
        if self.source or self.suggestion or self.example:
            return self.format()
        location = ""
        if self.line is not None and self.column is not None:
            location = f"{self.line}:{self.column}: "
        return f"{location}{self.message}"


class LexerError(NovaError):
    category = "Lexer Error"

    def __init__(self, message: str, line: int | None = None, column: int | None = None, **kwargs):
        super().__init__(message, line=line, column=column, category="Lexer Error", **kwargs)


class ParseError(NovaError):
    def __init__(self, message: str, line: int | None = None, column: int | None = None, **kwargs):
        super().__init__(message, line=line, column=column, category="Syntax Error", **kwargs)


class SemanticError(NovaError):
    def __init__(self, message: str, line: int | None = None, column: int | None = None, **kwargs):
        super().__init__(message, line=line, column=column, category="Semantic Error", **kwargs)


class NovaRuntimeError(NovaError):
    def __init__(self, message: str, line: int | None = None, column: int | None = None, **kwargs):
        super().__init__(message, line=line, column=column, category="Runtime Error", **kwargs)


class ModuleError(NovaError):
    def __init__(
        self,
        message: str,
        *,
        available: list[str] | None = None,
        line: int | None = None,
        column: int | None = None,
        **kwargs,
    ):
        self.available = available or []
        super().__init__(message, line=line, column=column, category="Module Error", **kwargs)

    def format(self) -> str:
        output = super().format()
        if not self.available:
            return output
        modules = "\n".join(f"  {name}" for name in self.available)
        return f"{output}\n\nAvailable modules:\n{modules}"


class AdapterError(NovaError):
    def __init__(self, message: str, line: int | None = None, column: int | None = None, **kwargs):
        super().__init__(message, line=line, column=column, category="Adapter Error", **kwargs)


class ExternalLibraryError(NovaError):
    def __init__(self, message: str, line: int | None = None, column: int | None = None, **kwargs):
        super().__init__(message, line=line, column=column, category="External Library Error", **kwargs)

