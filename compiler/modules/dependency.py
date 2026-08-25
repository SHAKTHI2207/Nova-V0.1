from __future__ import annotations

from dataclasses import dataclass
from importlib.util import find_spec


@dataclass(frozen=True)
class DependencyReport:
    available: list[str]
    missing: list[str]

    @property
    def ok(self) -> bool:
        return not self.missing


class DependencyValidator:
    def validate(self, dependencies: list[str]) -> DependencyReport:
        available: list[str] = []
        missing: list[str] = []

        for dependency in dependencies:
            if find_spec(dependency) is None:
                missing.append(dependency)
            else:
                available.append(dependency)

        return DependencyReport(available=available, missing=missing)

