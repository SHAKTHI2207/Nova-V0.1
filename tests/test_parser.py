import unittest

from compiler.ast import nodes
from compiler.ast.printer import print_ast
from compiler.frontend.lexer import Lexer
from compiler.parser.parser import Parser, ParserError


def parse_source(source: str) -> nodes.ProgramNode:
    tokens = Lexer(source).scan_tokens()
    return Parser(tokens).parse()


class ParserTests(unittest.TestCase):
    def test_parse_say_statement(self):
        program = parse_source('say "Hello"\n')

        self.assertEqual(
            print_ast(program),
            'ProgramNode\n`-- PrintNode\n    `-- StringLiteral("Hello")',
        )

    def test_parse_assignment(self):
        program = parse_source("age = 20\n")

        assignment = program.statements[0]

        self.assertIsInstance(assignment, nodes.AssignmentNode)
        self.assertEqual(assignment.name, "age")
        self.assertEqual(assignment.value, nodes.NumberLiteral(20))

    def test_parse_imports(self):
        program = parse_source('go math\ngo "./utils"\n')

        module_import = program.statements[0]
        path_import = program.statements[1]

        self.assertEqual(module_import, nodes.ImportNode("math", is_path=False))
        self.assertEqual(path_import, nodes.ImportNode("./utils", is_path=True))

    def test_parse_arithmetic_precedence(self):
        program = parse_source("say 1 + 2 * 3\n")

        expression = program.statements[0].expression

        self.assertIsInstance(expression, nodes.BinaryExpression)
        self.assertEqual(expression.operator.lexeme, "+")
        self.assertEqual(expression.left, nodes.NumberLiteral(1))
        self.assertIsInstance(expression.right, nodes.BinaryExpression)
        self.assertEqual(expression.right.operator.lexeme, "*")

    def test_parse_if_orelse_else(self):
        program = parse_source(
            'if age >= 18\n'
            '    say "Adult"\n'
            'orelse age >= 13\n'
            '    say "Teen"\n'
            'else\n'
            '    say "Child"\n'
        )

        if_node = program.statements[0]

        self.assertIsInstance(if_node, nodes.IfNode)
        self.assertEqual(len(if_node.then_body), 1)
        self.assertEqual(len(if_node.orelse_branches), 1)
        self.assertEqual(len(if_node.else_body), 1)

    def test_parse_repeat(self):
        program = parse_source('repeat 3\n    say "Done"\n')

        repeat = program.statements[0]

        self.assertIsInstance(repeat, nodes.RepeatNode)
        self.assertEqual(repeat.count, nodes.NumberLiteral(3))
        self.assertIsInstance(repeat.body[0], nodes.PrintNode)

    def test_parse_while(self):
        program = parse_source('while count < 5\n    say count\n')

        loop = program.statements[0]

        self.assertIsInstance(loop, nodes.WhileNode)
        self.assertIsInstance(loop.condition, nodes.BinaryExpression)
        self.assertEqual(loop.condition.left, nodes.Identifier("count"))
        self.assertEqual(loop.condition.right, nodes.NumberLiteral(5))
        self.assertEqual(loop.condition.operator.lexeme, "<")
        self.assertIsInstance(loop.body[0], nodes.PrintNode)

    def test_parse_function_return_and_call(self):
        program = parse_source(
            "fn add(a, b)\n"
            "    return a + b\n"
            "say add(1, 2)\n"
        )

        function = program.statements[0]
        call_print = program.statements[1]

        self.assertIsInstance(function, nodes.FunctionNode)
        self.assertEqual(function.name, "add")
        self.assertEqual(function.parameters, ["a", "b"])
        self.assertIsInstance(function.body[0], nodes.ReturnNode)
        self.assertIsInstance(function.body[0].value, nodes.BinaryExpression)

        self.assertIsInstance(call_print, nodes.PrintNode)
        self.assertIsInstance(call_print.expression, nodes.CallExpression)
        self.assertEqual(len(call_print.expression.arguments), 2)

    def test_missing_expression_reports_parser_error(self):
        with self.assertRaises(ParserError):
            parse_source("say\n")

    def test_ast_package_exports_core_types(self):
        from compiler.ast import Node, Statement, Expression, ProgramNode, PrintNode, NumberLiteral, NodeVisitor

        self.assertTrue(issubclass(ProgramNode, Node))
        self.assertTrue(issubclass(PrintNode, Statement))
        self.assertTrue(issubclass(NumberLiteral, Expression))
        self.assertTrue(issubclass(NodeVisitor, object))


if __name__ == "__main__":
    unittest.main()
