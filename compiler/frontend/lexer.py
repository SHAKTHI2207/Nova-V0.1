from __future__ import annotations

import sys
from pathlib import Path
from typing import Iterable

from .keywords import KEYWORDS
from .scanner import Scanner
from .token import Token
from .token_type import TokenType


class LexerError(Exception):
    def __init__(self, message: str, line: int, column: int):
        super().__init__(f"{line}:{column}: {message}")
        self.message = message
        self.line = line
        self.column = column


class Lexer:
    def __init__(self, source: str):
        self.source = source
        self.scanner = Scanner(source)
        self.tokens: list[Token] = []
        self.indents = [0]
        self.at_line_start = True
        self.line_has_tokens = False

    def scan_tokens(self) -> list[Token]:
        while not self.scanner.is_at_end():
            if self.at_line_start:
                self._scan_indentation()
                if self.scanner.is_at_end():
                    break

            char = self.scanner.peek()

            if char in " \t":
                self.scanner.advance()
            elif char == "#":
                self._skip_comment()
            elif char == "\n":
                self._scan_newline()
            else:
                self._scan_token()

        if self.line_has_tokens:
            self._add_token(TokenType.NEWLINE, "", None)
            self.line_has_tokens = False

        self._close_indents()
        self._add_token(TokenType.EOF, "", None)
        return self.tokens

    def _scan_indentation(self) -> None:
        indent = 0
        line = self.scanner.line
        column = self.scanner.column

        while self.scanner.peek() == " ":
            indent += 1
            self.scanner.advance()

        if self.scanner.peek() == "\t":
            raise LexerError("tabs are not allowed for indentation", line, column)

        if self.scanner.peek() in {"\n", "#", "\0"}:
            self.at_line_start = False
            return

        current_indent = self.indents[-1]

        if indent > current_indent:
            self.indents.append(indent)
            self._add_token_at(TokenType.INDENT, "", None, line, column)
        elif indent < current_indent:
            while indent < self.indents[-1]:
                self.indents.pop()
                self._add_token_at(TokenType.DEDENT, "", None, line, column)

            if indent != self.indents[-1]:
                raise LexerError("inconsistent dedent", line, column)

        self.at_line_start = False

    def _scan_token(self) -> None:
        line, column = self.scanner.position()
        char = self.scanner.advance()

        single_char_tokens = {
            "+": TokenType.PLUS,
            "-": TokenType.MINUS,
            "*": TokenType.STAR,
            "/": TokenType.SLASH,
            "%": TokenType.PERCENT,
            "(": TokenType.LEFT_PAREN,
            ")": TokenType.RIGHT_PAREN,
            "[": TokenType.LEFT_BRACKET,
            "]": TokenType.RIGHT_BRACKET,
            ",": TokenType.COMMA,
        }

        if char in single_char_tokens:
            self._add_token_at(single_char_tokens[char], char, None, line, column)
        elif char == "=":
            token_type = TokenType.EQUAL_EQUAL if self.scanner.match("=") else TokenType.EQUAL
            self._add_token_at(token_type, "==" if token_type == TokenType.EQUAL_EQUAL else "=", None, line, column)
        elif char == "!":
            if not self.scanner.match("="):
                raise LexerError("unexpected character '!'", line, column)
            self._add_token_at(TokenType.BANG_EQUAL, "!=", None, line, column)
        elif char == ">":
            token_type = TokenType.GREATER_EQUAL if self.scanner.match("=") else TokenType.GREATER
            self._add_token_at(token_type, ">=" if token_type == TokenType.GREATER_EQUAL else ">", None, line, column)
        elif char == "<":
            token_type = TokenType.LESS_EQUAL if self.scanner.match("=") else TokenType.LESS
            self._add_token_at(token_type, "<=" if token_type == TokenType.LESS_EQUAL else "<", None, line, column)
        elif char == '"':
            self._scan_string(line, column)
        elif char.isdigit():
            self._scan_number(char, line, column)
        elif self._is_identifier_start(char):
            self._scan_identifier(char, line, column)
        else:
            raise LexerError(f"unexpected character '{char}'", line, column)

    def _scan_string(self, line: int, column: int) -> None:
        chars: list[str] = []
        lexeme = ['"']

        while not self.scanner.is_at_end():
            char = self.scanner.advance()
            lexeme.append(char)

            if char == '"':
                self._add_token_at(TokenType.STRING, "".join(lexeme), "".join(chars), line, column)
                return

            if char == "\n":
                raise LexerError("unterminated string literal", line, column)

            if char == "\\":
                escaped = self._scan_escape(line, column)
                chars.append(escaped)
                lexeme.append(self.scanner.source[self.scanner.current - 1])
            else:
                chars.append(char)

        raise LexerError("unterminated string literal", line, column)

    def _scan_escape(self, line: int, column: int) -> str:
        if self.scanner.is_at_end():
            raise LexerError("unterminated string literal", line, column)

        escaped = self.scanner.advance()
        escapes = {
            "\\": "\\",
            '"': '"',
            "n": "\n",
            "t": "\t",
            "r": "\r",
        }

        if escaped not in escapes:
            raise LexerError(f"invalid escape sequence '\\{escaped}'", self.scanner.line, self.scanner.column - 1)

        return escapes[escaped]

    def _scan_number(self, first_char: str, line: int, column: int) -> None:
        chars = [first_char]

        while self.scanner.peek().isdigit():
            chars.append(self.scanner.advance())

        if self.scanner.peek() == ".":
            if not self.scanner.peek_next().isdigit():
                raise LexerError("invalid number literal", self.scanner.line, self.scanner.column)

            chars.append(self.scanner.advance())

            while self.scanner.peek().isdigit():
                chars.append(self.scanner.advance())

            if self.scanner.peek() == ".":
                raise LexerError("invalid number literal", self.scanner.line, self.scanner.column)

        lexeme = "".join(chars)
        literal = float(lexeme) if "." in lexeme else int(lexeme)
        self._add_token_at(TokenType.NUMBER, lexeme, literal, line, column)

    def _scan_identifier(self, first_char: str, line: int, column: int) -> None:
        chars = [first_char]

        while self._is_identifier_part(self.scanner.peek()):
            chars.append(self.scanner.advance())

        lexeme = "".join(chars)
        token_type = KEYWORDS.get(lexeme, TokenType.IDENTIFIER)
        literal = True if token_type == TokenType.TRUE else False if token_type == TokenType.FALSE else None
        self._add_token_at(token_type, lexeme, literal, line, column)

    def _scan_newline(self) -> None:
        self.scanner.advance()

        if self.line_has_tokens:
            self._add_token_at(TokenType.NEWLINE, "", None, self.scanner.line - 1, 1)
            self.line_has_tokens = False

        self.at_line_start = True

    def _skip_comment(self) -> None:
        while self.scanner.peek() not in {"\n", "\0"}:
            self.scanner.advance()

    def _close_indents(self) -> None:
        while len(self.indents) > 1:
            self.indents.pop()
            self._add_token(TokenType.DEDENT, "", None)

    def _add_token(self, token_type: TokenType, lexeme: str, literal: object) -> None:
        line, column = self.scanner.position()
        self._add_token_at(token_type, lexeme, literal, line, column)

    def _add_token_at(self, token_type: TokenType, lexeme: str, literal: object, line: int, column: int) -> None:
        self.tokens.append(Token(token_type, lexeme, literal, line, column))

        if token_type not in {TokenType.NEWLINE, TokenType.INDENT, TokenType.DEDENT, TokenType.EOF}:
            self.line_has_tokens = True

    @staticmethod
    def _is_identifier_start(char: str) -> bool:
        return char.isalpha() or char == "_"

    @staticmethod
    def _is_identifier_part(char: str) -> bool:
        return char.isalnum() or char == "_"


def format_tokens(tokens: Iterable[Token]) -> str:
    return "\n".join(token.display() for token in tokens)


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv

    if len(args) != 1:
        print("usage: python -m compiler.frontend.lexer <source.nv>", file=sys.stderr)
        return 2

    source_path = Path(args[0])

    try:
        tokens = Lexer(source_path.read_text()).scan_tokens()
    except OSError as exc:
        print(exc, file=sys.stderr)
        return 1
    except LexerError as exc:
        print(f"{source_path}:{exc}", file=sys.stderr)
        return 1

    print(format_tokens(tokens))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

