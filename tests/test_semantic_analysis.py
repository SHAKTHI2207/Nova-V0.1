import unittest

from compiler.ast import nodes
from compiler.frontend.lexer import Lexer
from compiler.parser.parser import Parser
from compiler.semantic.analyzer import SemanticAnalyzer
from compiler.semantic.errors import SemanticError


class SemanticAnalysisTests(unittest.TestCase):
    def parse_source(self, source: str) -> nodes.ProgramNode:
        tokens = Lexer(source).scan_tokens()
        return Parser(tokens).parse()

    def test_reports_undefined_variable(self):
        program = self.parse_source('say banana\n')
        analyzer = SemanticAnalyzer()

        with self.assertRaises(SemanticError):
            analyzer.analyze(program)

    def test_reports_argument_count_mismatch(self):
        program = self.parse_source(
            'fn add(a, b)\n'
            '    return a + b\n'
            'say add(1)\n'
        )
        analyzer = SemanticAnalyzer()

        with self.assertRaises(SemanticError):
            analyzer.analyze(program)


if __name__ == "__main__":
    unittest.main()
