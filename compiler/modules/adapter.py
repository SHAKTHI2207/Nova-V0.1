from __future__ import annotations

from compiler.modules.module import NovaModule


class ModuleAdapter(NovaModule):
    """Simple adapter shell for future Nova stdlib modules."""

    def __init__(self, name: str, backend: str | None = None, dependencies: list[str] | None = None) -> None:
        super().__init__(name=name, dependencies=dependencies)
        self.backend = backend

    def describe(self) -> str:
        if self.backend:
            return f"{self.name} -> {self.backend}"
        return self.name

    def api(self) -> dict[str, object]:
        return {}

    def execute(self, operation: str, *args: object, **kwargs: object) -> object:
        raise NotImplementedError(f"module '{self.name}' does not implement '{operation}' yet")

from compiler.modules.registry import ModuleRegistry

__all__ = ["ModuleAdapter", "ModuleRegistry"]
