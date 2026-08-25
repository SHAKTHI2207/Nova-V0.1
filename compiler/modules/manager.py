from __future__ import annotations

from dataclasses import dataclass

from compiler.modules.adapter import ModuleAdapter
from compiler.modules.adapter_manager import AdapterManager
from compiler.modules.dependency import DependencyReport, DependencyValidator
from compiler.modules.registry import ModuleRegistry


@dataclass(frozen=True)
class ModuleLoadResult:
    module: ModuleAdapter
    dependencies: DependencyReport
    messages: list[str]


class ModuleManager:
    def __init__(
        self,
        registry: ModuleRegistry | None = None,
        adapter_manager: AdapterManager | None = None,
        dependency_validator: DependencyValidator | None = None,
    ) -> None:
        self.registry = registry or ModuleRegistry()
        self.adapter_manager = adapter_manager or AdapterManager()
        self.dependency_validator = dependency_validator or DependencyValidator()

    def register(
        self,
        name: str,
        backend: str | None = None,
        dependencies: list[str] | None = None,
    ) -> ModuleAdapter:
        module = self.registry.register(name, backend=backend, dependencies=dependencies)
        self.adapter_manager.register(module)
        return module

    def register_adapter(self, module: ModuleAdapter) -> ModuleAdapter:
        self.registry.register_adapter(module)
        self.adapter_manager.register(module)
        return module

    def load(self, name: str) -> ModuleLoadResult:
        module = self.registry.require(name)
        messages = [f"Loading {name}..."]

        module.load()
        messages.append("Checking dependencies...")

        dependency_report = module.validate(self.dependency_validator)
        for dependency in dependency_report.available:
            messages.append(f"+ {dependency}")
        for dependency in dependency_report.missing:
            messages.append(f"! {dependency}")

        if not dependency_report.ok:
            return ModuleLoadResult(module=module, dependencies=dependency_report, messages=messages)

        module.initialize()
        module.mark_ready()
        messages.append(f"{name} ready.")
        return ModuleLoadResult(module=module, dependencies=dependency_report, messages=messages)
