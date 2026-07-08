from dataclasses import dataclass
from typing import Any

from .token_type import TokenType


@dataclass(frozen=True)
class Token:
    type: TokenType
    lexeme: str
    literal: Any
    line: int
    column: int

    def display(self) -> str:
        if self.type == TokenType.STRING:
            return f"{self.type.name}({self.lexeme})"

        if self.type in {TokenType.IDENTIFIER, TokenType.NUMBER}:
            return f"{self.type.name}({self.lexeme})"

        return self.type.name

    def __repr__(self) -> str:
        return f"{self.display()} [{self.line}:{self.column}]"
