from __future__ import annotations


class Emitter:
    def __init__(self) -> None:
        self.lines: list[str] = []

    def emit(self, line: str) -> None:
        self.lines.append(line)

    def emit_line(self, line: str = "") -> None:
        self.lines.append(line)

    def to_string(self) -> str:
        return "\n".join(self.lines)
