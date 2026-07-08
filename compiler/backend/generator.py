from __future__ import annotations

from compiler.ast import nodes
from compiler.backend.emitter import Emitter
from compiler.backend.templates import FOOTER, HEADER


class CGenerator:
    def __init__(self) -> None:
        self.emitter = Emitter()

    def generate(self, program: nodes.ProgramNode) -> str:
        self.emitter = Emitter()
        self.emitter.emit(HEADER)
        for statement in program.statements:
            self._generate_statement(statement)
        self.emitter.emit(FOOTER)
        return self.emitter.to_string()

    def _generate_statement(self, statement: nodes.Statement) -> None:
        if isinstance(statement, nodes.PrintNode):
            self._generate_print(statement)
        elif isinstance(statement, nodes.AssignmentNode):
            self._generate_assignment(statement)
        elif isinstance(statement, nodes.ExpressionStatementNode):
            self._generate_expression(statement.expression)
        elif isinstance(statement, nodes.IfNode):
            self._generate_if(statement)
        elif isinstance(statement, nodes.RepeatNode):
            self._generate_repeat(statement)
        else:
            self.emitter.emit_line("// unsupported statement")

    def _generate_print(self, node: nodes.PrintNode) -> None:
        expression_code = self._generate_expression_code(node.expression)
        if isinstance(node.expression, nodes.StringLiteral):
            self.emitter.emit_line(f"    printf(\"%s\\n\", {expression_code});")
        else:
            self.emitter.emit_line(f"    nova_print_double({expression_code});")

    def _generate_assignment(self, node: nodes.AssignmentNode) -> None:
        self.emitter.emit_line(f"    double {node.name} = {self._generate_expression_code(node.value)};")

    def _generate_if(self, node: nodes.IfNode) -> None:
        self.emitter.emit_line(f"    if ({self._generate_expression_code(node.condition)})")
        self.emitter.emit_line("    {")
        for statement in node.then_body:
            self._generate_statement(statement)
        self.emitter.emit_line("    }")

    def _generate_repeat(self, node: nodes.RepeatNode) -> None:
        self.emitter.emit_line(f"    for (int i = 0; i < {self._generate_expression_code(node.count)}; i++)")
        self.emitter.emit_line("    {")
        for statement in node.body:
            self._generate_statement(statement)
        self.emitter.emit_line("    }")

    def _generate_expression(self, expression: nodes.Expression) -> str:
        if isinstance(expression, nodes.NumberLiteral):
            return str(expression.value)
        if isinstance(expression, nodes.StringLiteral):
            return '"' + expression.value.replace('"', '\\"') + '"'
        if isinstance(expression, nodes.Identifier):
            return expression.name
        if isinstance(expression, nodes.BinaryExpression):
            return f"({self._generate_expression(expression.left)} {expression.operator.lexeme} {self._generate_expression(expression.right)})"
        if isinstance(expression, nodes.UnaryExpression):
            return f"{expression.operator.lexeme}{self._generate_expression(expression.operand)}"
        return "0"

    def _generate_expression_code(self, expression: nodes.Expression) -> str:
        return self._generate_expression(expression)
