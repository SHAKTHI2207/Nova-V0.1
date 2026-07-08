from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

from .types import TypeInfo


@dataclass
class Symbol:
    name: str
    type_info: TypeInfo
    kind: str


@dataclass
class Scope:
    name: str
    enclosing: Optional["Scope"] = None
    symbols: dict[str, Symbol] = field(default_factory=dict)

    def define(self, symbol: Symbol) -> None:
        self.symbols[symbol.name] = symbol

    def resolve(self, name: str) -> Optional[Symbol]:
        if name in self.symbols:
            return self.symbols[name]
        if self.enclosing is not None:
            return self.enclosing.resolve(name)
        return None
