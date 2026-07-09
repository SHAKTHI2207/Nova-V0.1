from __future__ import annotations

from typing import Any


class ModuleAdapter:
    """Simple adapter shell for future Nova stdlib modules."""

    def __init__(self, name: str, backend: str | None = None) -> None:
        self.name = name
        self.backend = backend

    def describe(self) -> str:
        if self.backend:
            return f"{self.name} -> {self.backend}"
        return self.name


class ModuleRegistry:
    def __init__(self) -> None:
        self.modules: dict[str, ModuleAdapter] = {}

    def register(self, name: str, backend: str | None = None) -> ModuleAdapter:
        adapter = ModuleAdapter(name=name, backend=backend)
        self.modules[name] = adapter
        return adapter

    def list_modules(self) -> list[str]:
        return sorted(self.modules)

    def get(self, name: str) -> ModuleAdapter | None:
        return self.modules.get(name)
