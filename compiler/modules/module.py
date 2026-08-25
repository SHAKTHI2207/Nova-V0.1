from __future__ import annotations

from abc import ABC, abstractmethod
from enum import Enum


class ModuleState(Enum):
    REGISTERED = "registered"
    LOADED = "loaded"
    INITIALIZED = "initialized"
    READY = "ready"
    CLEANED = "cleaned"


class NovaModule(ABC):
    def __init__(self, name: str, dependencies: list[str] | None = None) -> None:
        self.name = name
        self.dependencies = dependencies or []
        self.state = ModuleState.REGISTERED

    def load(self) -> None:
        self.state = ModuleState.LOADED

    def initialize(self) -> None:
        self.state = ModuleState.INITIALIZED

    def validate(self, validator) -> object:
        return validator.validate(self.dependencies)

    def mark_ready(self) -> None:
        self.state = ModuleState.READY

    @abstractmethod
    def execute(self, operation: str, *args: object, **kwargs: object) -> object:
        raise NotImplementedError

    def cleanup(self) -> None:
        self.state = ModuleState.CLEANED
