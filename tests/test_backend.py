import unittest

from compiler.ast import nodes
from compiler.backend.generator import CGenerator
from compiler.frontend.lexer import Lexer
from compiler.parser.parser import Parser
from compiler.semantic.analyzer import SemanticAnalyzer


class BackendTests(unittest.TestCase):
    def parse_source(self, source: str) -> nodes.ProgramNode:
        tokens = Lexer(source).scan_tokens()
        program = Parser(tokens).parse()
        SemanticAnalyzer().analyze(program)
        return program

    def test_generates_c_for_print_statement(self):
        program = self.parse_source('say "Hello"\n')
        generated = CGenerator().generate(program)

        self.assertIn('nova_print_double', generated)
        self.assertIn('int main(void)', generated)

    def test_generates_string_print_with_printf(self):
        program = self.parse_source('say "Hello"\n')
        generated = CGenerator().generate(program)

        self.assertIn('printf("%s\\n"', generated)
        self.assertNotIn('nova_print_double("Hello"', generated)

    def test_generates_while_loop(self):
        program = self.parse_source('count = 0\nwhile count < 3\n    say count\n')
        generated = CGenerator().generate(program)

        self.assertIn('while (', generated)
        self.assertIn('count < 3', generated)

    def test_reuses_existing_variables_for_reassignment(self):
        program = self.parse_source('count = 0\ncount = count + 1\n')
        generated = CGenerator().generate(program)

        self.assertIn('double count = 0;', generated)
        self.assertIn('count = (count + 1);', generated)
        self.assertNotIn('double count = count + 1;', generated)

    def test_generates_string_assignment_for_input_call(self):
        program = self.parse_source('name = input("Name: ")\n')
        generated = CGenerator().generate(program)

        self.assertIn('char* name = nova_input("Name: ");', generated)


if __name__ == "__main__":
    unittest.main()
