from __future__ import annotations

from .scope import Scope, Symbol


class SymbolTable:
    def __init__(self):
        self.root = Scope("global")
        self.current = self.root

    def push_scope(self, name: str) -> Scope:
        scope = Scope(name, enclosing=self.current)
        self.current = scope
        return scope

    def pop_scope(self) -> Scope:
        if self.current.enclosing is None:
            raise RuntimeError("cannot pop global scope")
        scope = self.current
        self.current = self.current.enclosing
        return scope

    def define(self, symbol: Symbol) -> None:
        self.current.define(symbol)

    def resolve(self, name: str) -> Symbol | None:
        return self.current.resolve(name)
