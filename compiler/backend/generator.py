from __future__ import annotations

from compiler.ast import nodes
from compiler.backend.emitter import Emitter
from compiler.backend.templates import FOOTER, HEADER


class CGenerator:
    def __init__(self) -> None:
        self.emitter = Emitter()
        self.declared_variables: set[str] = set()
        self.variable_types = {}

    def generate(self, program: nodes.ProgramNode) -> str:
        self.emitter = Emitter()
        self.declared_variables = set()
        self.variable_types = {}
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
        elif isinstance(statement, nodes.WhileNode):
            self._generate_while(statement)
        else:
            self.emitter.emit_line("// unsupported statement")

    def _generate_print(self, node: nodes.PrintNode) -> None:
        expression_code = self._generate_expression_code(node.expression)
        if self._expression_is_string(node.expression):
            self.emitter.emit_line(f"    printf(\"%s\\n\", {expression_code});")
        else:
            self.emitter.emit_line(f"    nova_print_double({expression_code});")

    def _generate_assignment(self, node: nodes.AssignmentNode) -> None:
        expr_code = self._generate_expression_code(node.value)
        if node.name in self.declared_variables:
            self.emitter.emit_line(f"    {node.name} = {expr_code};")
            return

        if self._expression_is_string(node.value):
            self.variable_types[node.name] = "string"
            self.emitter.emit_line(f"    char* {node.name} = {expr_code};")
        else:
            self.variable_types[node.name] = "number"
            self.emitter.emit_line(f"    double {node.name} = {expr_code};")
        self.declared_variables.add(node.name)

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

    def _generate_while(self, node: nodes.WhileNode) -> None:
        self.emitter.emit_line(f"    while ({self._generate_expression_code(node.condition)})")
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
        if hasattr(nodes, 'CallExpression') and isinstance(expression, nodes.CallExpression):
            if isinstance(expression.callee, nodes.Identifier) and expression.callee.name == "input":
                prompt = '""'
                if expression.arguments:
                    prompt = self._generate_expression(expression.arguments[0])
                return f"nova_input({prompt})"
            return f"/* call to {getattr(expression.callee, 'name', 'unknown')} */ 0"
        return "0"

    def _expression_is_string(self, expression: nodes.Expression) -> bool:
        if isinstance(expression, nodes.StringLiteral):
            return True
        if isinstance(expression, nodes.Identifier):
            return self.variable_types.get(expression.name) == "string"
        if hasattr(nodes, 'CallExpression') and isinstance(expression, nodes.CallExpression):
            if isinstance(expression.callee, nodes.Identifier) and expression.callee.name == "input":
                return True
        return False

    def _generate_expression_code(self, expression: nodes.Expression) -> str:
        return self._generate_expression(expression)
