from __future__ import annotations

from dataclasses import dataclass

from compiler.frontend.token import Token

from .node import Expression


@dataclass(frozen=True)
class BinaryExpression(Expression):
    left: Expression
    operator: Token
    right: Expression


@dataclass(frozen=True)
class UnaryExpression(Expression):
    operator: Token
    operand: Expression


@dataclass(frozen=True)
class Identifier(Expression):
    name: str


@dataclass(frozen=True)
class NumberLiteral(Expression):
    value: int | float


@dataclass(frozen=True)
class StringLiteral(Expression):
    value: str


@dataclass(frozen=True)
class BooleanLiteral(Expression):
    value: bool


@dataclass(frozen=True)
class CallExpression(Expression):
    callee: Expression
    arguments: list[Expression]
