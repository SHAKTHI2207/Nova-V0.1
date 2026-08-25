from __future__ import annotations

from pathlib import Path

from compiler.ast import nodes
from compiler.backend.generator import CGenerator
from compiler.frontend.lexer import Lexer
from compiler.parser.parser import Parser
from compiler.semantic.analyzer import SemanticAnalyzer


class NovaCompiler:
    def __init__(self) -> None:
        self.analyzer = SemanticAnalyzer()
        self.generator = CGenerator()

    def compile_source(self, source: str) -> str:
        tokens = Lexer(source).scan_tokens()
        program = Parser(tokens).parse()
        self.analyzer.analyze(program)
        return self.generator.generate(program)

    def validate_source(self, source: str) -> None:
        tokens = Lexer(source).scan_tokens()
        program = Parser(tokens).parse()
        self.analyzer.analyze(program)

    def compile_file(self, path: str | Path) -> str:
        source_path = Path(path)
        source = source_path.read_text()
        return self.compile_source(source)

    def validate_file(self, path: str | Path) -> None:
        source_path = Path(path)
        source = source_path.read_text()
        self.validate_source(source)
