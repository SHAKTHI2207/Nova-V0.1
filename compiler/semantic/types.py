from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class TypeInfo:
    name: str


NUMBER = TypeInfo("Number")
STRING = TypeInfo("String")
BOOLEAN = TypeInfo("Boolean")
ANY = TypeInfo("Any")


class FunctionType(TypeInfo):
    def __init__(self, parameters: list[TypeInfo], return_type: TypeInfo):
        super().__init__("Function")
        self.parameters = parameters
        self.return_type = return_type
