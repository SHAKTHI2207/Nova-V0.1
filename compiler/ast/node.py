from __future__ import annotations

from dataclasses import dataclass


class Node:
    pass


class Statement(Node):
    pass


class Expression(Node):
    pass


@dataclass(frozen=True)
class ProgramNode(Node):
    statements: list[Statement]
