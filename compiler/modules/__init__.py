"""Module system for Nova runtime and stdlib integration."""

from compiler.modules.adapter import ModuleAdapter
from compiler.modules.adapter_manager import AdapterManager
from compiler.modules.dependency import DependencyReport, DependencyValidator
from compiler.modules.manager import ModuleLoadResult, ModuleManager
from compiler.modules.module import ModuleState, NovaModule
from compiler.modules.registry import ModuleRegistry

__all__ = [
    "AdapterManager",
    "DependencyReport",
    "DependencyValidator",
    "ModuleAdapter",
    "ModuleLoadResult",
    "ModuleManager",
    "ModuleRegistry",
    "ModuleState",
    "NovaModule",
]
