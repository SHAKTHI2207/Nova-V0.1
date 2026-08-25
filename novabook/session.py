from __future__ import annotations

from dataclasses import dataclass, field
from itertools import count
from typing import Any


@dataclass
class NotebookCell:
    id: int
    kind: str
    source: str
    output: dict[str, Any] | None = None


class NotebookSession:
    def __init__(self) -> None:
        self._ids = count(1)
        self.cells: list[NotebookCell] = []
        self.variables: dict[str, Any] = {}
        self.history: list[str] = []
        self.modules: list[str] = []

    def add_cell(self, kind: str, source: str) -> NotebookCell:
        cell = NotebookCell(id=next(self._ids), kind=kind, source=source)
        self.cells.append(cell)
        return cell

    def record(self, source: str) -> None:
        stripped = source.strip()
        if stripped:
            self.history.append(stripped)

    def snapshot(self) -> dict[str, Any]:
        return {
            "variables": self.variables,
            "history": self.history,
            "modules": self.modules,
            "cells": [
                {
                    "id": cell.id,
                    "kind": cell.kind,
                    "source": cell.source,
                    "output": cell.output,
                }
                for cell in self.cells
            ],
        }

