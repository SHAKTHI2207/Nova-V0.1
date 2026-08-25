from __future__ import annotations

from compiler.errors import AdapterError
from compiler.modules.adapter import ModuleAdapter


class AdapterManager:
    def __init__(self) -> None:
        self.adapters: dict[str, ModuleAdapter] = {}

    def register(self, adapter: ModuleAdapter) -> ModuleAdapter:
        self.adapters[adapter.name] = adapter
        return adapter

    def get(self, name: str) -> ModuleAdapter | None:
        return self.adapters.get(name)

    def require(self, name: str) -> ModuleAdapter:
        adapter = self.get(name)
        if adapter is None:
            raise AdapterError(
                f"Adapter '{name}' is not registered.",
                suggestion="Register the module adapter before resolving it.",
            )
        return adapter

    def list_adapters(self) -> list[str]:
        return sorted(self.adapters)
