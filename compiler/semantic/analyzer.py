from __future__ import annotations

from compiler.ast import nodes
from compiler.ast.visitor import NodeVisitor
from compiler.frontend.token import Token
from compiler.frontend.token_type import TokenType

from .diagnostics import Diagnostics
from .errors import SemanticError
from .scope import Symbol
from .symbol_table import SymbolTable
from .types import ANY, BOOLEAN, NUMBER, STRING, FunctionType, TypeInfo


class SemanticAnalyzer(NodeVisitor):
    def __init__(self):
        self.symbol_table = SymbolTable()
        self.diagnostics = Diagnostics()
        self._register_builtins()

    def _register_builtins(self) -> None:
        self.symbol_table.define(Symbol("input", FunctionType([STRING], STRING), "function"))
        self.symbol_table.define(Symbol("say", FunctionType([ANY], ANY), "function"))

    def analyze(self, program: nodes.ProgramNode) -> None:
        self.visit(program)
        self.diagnostics.raise_if_errors()

    def visit_ProgramNode(self, node: nodes.ProgramNode) -> None:
        for statement in node.statements:
            self.visit(statement)

    def visit_ImportNode(self, node: nodes.ImportNode) -> None:
        return None

    def visit_PrintNode(self, node: nodes.PrintNode) -> None:
        self.visit(node.expression)

    def visit_AssignmentNode(self, node: nodes.AssignmentNode) -> None:
        value_type = self._expression_type(node.value)
        self.symbol_table.define(Symbol(node.name, value_type, "variable"))

    def visit_IfNode(self, node: nodes.IfNode) -> None:
        self.visit(node.condition)
        self.symbol_table.push_scope("if")
        for statement in node.then_body:
            self.visit(statement)
        self.symbol_table.pop_scope()

        for branch in node.orelse_branches:
            self.visit(branch.condition)
            self.symbol_table.push_scope("elif")
            for statement in branch.body:
                self.visit(statement)
            self.symbol_table.pop_scope()

        if node.else_body is not None:
            self.symbol_table.push_scope("else")
            for statement in node.else_body:
                self.visit(statement)
            self.symbol_table.pop_scope()

    def visit_OrelseBranch(self, node: nodes.OrelseBranch) -> None:
        self.visit(node.condition)
        for statement in node.body:
            self.visit(statement)

    def visit_RepeatNode(self, node: nodes.RepeatNode) -> None:
        self.visit(node.count)
        self.symbol_table.push_scope("repeat")
        for statement in node.body:
            self.visit(statement)
        self.symbol_table.pop_scope()

    def visit_WhileNode(self, node: nodes.WhileNode) -> None:
        self.visit(node.condition)
        self.symbol_table.push_scope("while")
        for statement in node.body:
            self.visit(statement)
        self.symbol_table.pop_scope()

    def visit_FunctionNode(self, node: nodes.FunctionNode) -> None:
        function_type = FunctionType([ANY for _ in node.parameters], ANY)
        self.symbol_table.define(Symbol(node.name, function_type, "function"))
        self.symbol_table.push_scope(node.name)
        for parameter in node.parameters:
            self.symbol_table.define(Symbol(parameter, ANY, "parameter"))
        for statement in node.body:
            self.visit(statement)
        self.symbol_table.pop_scope()

    def visit_ReturnNode(self, node: nodes.ReturnNode) -> None:
        if node.value is not None:
            self.visit(node.value)

    def visit_ExpressionStatementNode(self, node: nodes.ExpressionStatementNode) -> None:
        self.visit(node.expression)

    def visit_BinaryExpression(self, node: nodes.BinaryExpression) -> None:
        left_type = self._expression_type(node.left)
        right_type = self._expression_type(node.right)
        if node.operator.type in {TokenType.PLUS, TokenType.MINUS, TokenType.STAR, TokenType.SLASH, TokenType.PERCENT}:
            if left_type != NUMBER or right_type != NUMBER:
                self.diagnostics.error(
                    f"operator '{node.operator.lexeme}' requires numeric operands",
                    line=node.operator.line,
                    column=node.operator.column,
                )

    def visit_UnaryExpression(self, node: nodes.UnaryExpression) -> None:
        self._expression_type(node.operand)

    def visit_Identifier(self, node: nodes.Identifier) -> None:
        symbol = self.symbol_table.resolve(node.name)
        if symbol is None:
            self.diagnostics.error(
                f"undefined variable '{node.name}'",
                line=0,
                column=0,
            )

    def visit_NumberLiteral(self, node: nodes.NumberLiteral) -> None:
        return None

    def visit_StringLiteral(self, node: nodes.StringLiteral) -> None:
        return None

    def visit_BooleanLiteral(self, node: nodes.BooleanLiteral) -> None:
        return None

    def visit_CallExpression(self, node: nodes.CallExpression) -> None:
        callee_type = self._expression_type(node.callee)
        if not isinstance(callee_type, FunctionType):
            self.diagnostics.error("call target is not callable")
            return
        if len(node.arguments) != len(callee_type.parameters):
            self.diagnostics.error(
                f"function expects {len(callee_type.parameters)} arguments but got {len(node.arguments)}"
            )

    def _expression_type(self, expression: nodes.Expression) -> TypeInfo:
        if isinstance(expression, nodes.NumberLiteral):
            return NUMBER
        if isinstance(expression, nodes.StringLiteral):
            return STRING
        if isinstance(expression, nodes.BooleanLiteral):
            return BOOLEAN
        if isinstance(expression, nodes.Identifier):
            self.visit(expression)
            symbol = self.symbol_table.resolve(expression.name)
            return symbol.type_info if symbol is not None else ANY
        if isinstance(expression, nodes.BinaryExpression):
            self.visit(expression)
            return NUMBER
        if isinstance(expression, nodes.UnaryExpression):
            self.visit(expression)
            return NUMBER
        if isinstance(expression, nodes.CallExpression):
            self.visit(expression)
            callee_symbol = self.symbol_table.resolve(expression.callee.name) if isinstance(expression.callee, nodes.Identifier) else None
            if callee_symbol is not None and isinstance(callee_symbol.type_info, FunctionType):
                return callee_symbol.type_info.return_type
            return ANY
        return ANY
