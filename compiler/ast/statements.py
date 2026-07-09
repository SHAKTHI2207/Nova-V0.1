from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from .node import Expression, Node, Statement


@dataclass(frozen=True)
class ImportNode(Statement):
    target: str
    is_path: bool


@dataclass(frozen=True)
class PrintNode(Statement):
    expression: Expression


@dataclass(frozen=True)
class AssignmentNode(Statement):
    name: str
    value: Expression


@dataclass(frozen=True)
class OrelseBranch(Node):
    condition: Expression
    body: list[Statement]


@dataclass(frozen=True)
class IfNode(Statement):
    condition: Expression
    then_body: list[Statement]
    orelse_branches: list[OrelseBranch]
    else_body: Optional[list[Statement]]


@dataclass(frozen=True)
class RepeatNode(Statement):
    count: Expression
    body: list[Statement]


@dataclass(frozen=True)
class WhileNode(Statement):
    condition: Expression
    body: list[Statement]


@dataclass(frozen=True)
class FunctionNode(Statement):
    name: str
    parameters: list[str]
    body: list[Statement]


@dataclass(frozen=True)
class ReturnNode(Statement):
    value: Optional[Expression]


@dataclass(frozen=True)
class ExpressionStatementNode(Statement):
    expression: Expression
