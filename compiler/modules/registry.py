from __future__ import annotations

from compiler.errors import ModuleError
from compiler.modules.adapter import ModuleAdapter


class ModuleRegistry:
    def __init__(self) -> None:
        self.modules: dict[str, ModuleAdapter] = {}

    def register(
        self,
        name: str,
        backend: str | None = None,
        dependencies: list[str] | None = None,
    ) -> ModuleAdapter:
        adapter = ModuleAdapter(name=name, backend=backend, dependencies=dependencies)
        self.modules[name] = adapter
        return adapter

    def register_adapter(self, adapter: ModuleAdapter) -> ModuleAdapter:
        self.modules[adapter.name] = adapter
        return adapter

    def list_modules(self) -> list[str]:
        return sorted(self.modules)

    def get(self, name: str) -> ModuleAdapter | None:
        return self.modules.get(name)

    def require(self, name: str) -> ModuleAdapter:
        module = self.get(name)
        if module is None:
            raise ModuleError(
                f"Module '{name}' could not be found.",
                available=self.list_modules(),
                suggestion="Use one of the available module names.",
            )
        return module
