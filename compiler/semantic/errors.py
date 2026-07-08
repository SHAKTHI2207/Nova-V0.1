from __future__ import annotations


class SemanticError(Exception):
    def __init__(self, message: str, *, line: int | None = None, column: int | None = None):
        self.message = message
        self.line = line
        self.column = column
        super().__init__(message)

    def __str__(self) -> str:
        location = ""
        if self.line is not None and self.column is not None:
            location = f"{self.line}:{self.column}: "
        return f"{location}{self.message}"
