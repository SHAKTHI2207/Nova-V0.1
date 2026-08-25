from __future__ import annotations

import sys
from pathlib import Path

from compiler.ast import nodes
from compiler.ast.printer import print_ast
from compiler.errors import ParseError
from compiler.frontend.lexer import Lexer, LexerError
from compiler.frontend.token import Token
from compiler.frontend.token_type import TokenType


class ParserError(ParseError):
    def __init__(self, token: Token, message: str):
        self.token = token
        super().__init__(message, line=token.line, column=token.column)


class Parser:
    def __init__(self, tokens: list[Token]):
        self.tokens = tokens
        self.current = 0

    def parse(self) -> nodes.ProgramNode:
        statements: list[nodes.Statement] = []

        while not self.is_at_end():
            if self.match(TokenType.NEWLINE):
                continue
            statements.append(self.statement())

        return nodes.ProgramNode(statements)

    def statement(self) -> nodes.Statement:
        if self.match(TokenType.GO):
            return self.import_statement()
        if self.match(TokenType.FN):
            return self.function_statement()
        if self.match(TokenType.IF):
            return self.if_statement()
        if self.match(TokenType.REPEAT):
            return self.repeat_statement()
        if self.match(TokenType.WHILE):
            return self.while_statement()
        if self.match(TokenType.RETURN):
            return self.return_statement()
        if self.match(TokenType.SAY):
            return self.say_statement()
        if self.check(TokenType.IDENTIFIER) and self.check_next(TokenType.EQUAL):
            return self.assignment_statement()
        return self.expression_statement()

    def import_statement(self) -> nodes.ImportNode:
        if self.match(TokenType.IDENTIFIER):
            return nodes.ImportNode(self.previous().lexeme, is_path=False)
        if self.match(TokenType.STRING):
            return nodes.ImportNode(self.previous().literal, is_path=True)
        raise ParserError(self.peek(), "expected module name or path after 'go'")

    def function_statement(self) -> nodes.FunctionNode:
        name = self.consume(TokenType.IDENTIFIER, "expected function name")
        self.consume(TokenType.LEFT_PAREN, "expected '(' after function name")

        parameters: list[str] = []
        if not self.check(TokenType.RIGHT_PAREN):
            parameters.append(self.consume(TokenType.IDENTIFIER, "expected parameter name").lexeme)
            while self.match(TokenType.COMMA):
                parameters.append(self.consume(TokenType.IDENTIFIER, "expected parameter name").lexeme)

        self.consume(TokenType.RIGHT_PAREN, "expected ')' after parameters")
        body = self.block()
        return nodes.FunctionNode(name.lexeme, parameters, body)

    def if_statement(self) -> nodes.IfNode:
        condition = self.expression()
        then_body = self.block()
        orelse_branches: list[nodes.OrelseBranch] = []

        while self.match(TokenType.ORELSE):
            branch_condition = self.expression()
            branch_body = self.block()
            orelse_branches.append(nodes.OrelseBranch(branch_condition, branch_body))

        else_body = self.block() if self.match(TokenType.ELSE) else None
        return nodes.IfNode(condition, then_body, orelse_branches, else_body)

    def repeat_statement(self) -> nodes.RepeatNode:
        count = self.expression()
        body = self.block()
        return nodes.RepeatNode(count, body)

    def while_statement(self) -> nodes.WhileNode:
        condition = self.expression()
        body = self.block()
        return nodes.WhileNode(condition, body)

    def return_statement(self) -> nodes.ReturnNode:
        if self.check(TokenType.NEWLINE) or self.check(TokenType.DEDENT) or self.check(TokenType.EOF):
            return nodes.ReturnNode(None)
        return nodes.ReturnNode(self.expression())

    def say_statement(self) -> nodes.PrintNode:
        return nodes.PrintNode(self.expression())

    def assignment_statement(self) -> nodes.AssignmentNode:
        name = self.consume(TokenType.IDENTIFIER, "expected assignment target")
        self.consume(TokenType.EQUAL, "expected '=' after assignment target")
        return nodes.AssignmentNode(name.lexeme, self.expression())

    def expression_statement(self) -> nodes.ExpressionStatementNode:
        return nodes.ExpressionStatementNode(self.expression())

    def block(self) -> list[nodes.Statement]:
        self.consume(TokenType.NEWLINE, "expected newline before block")
        self.consume(TokenType.INDENT, "expected indented block")

        statements: list[nodes.Statement] = []
        while not self.check(TokenType.DEDENT) and not self.is_at_end():
            if self.match(TokenType.NEWLINE):
                continue
            statements.append(self.statement())

        self.consume(TokenType.DEDENT, "expected end of block")
        return statements

    def expression(self) -> nodes.Expression:
        return self.logical_or()

    def logical_or(self) -> nodes.Expression:
        return self.binary_left(self.logical_and, TokenType.OR)

    def logical_and(self) -> nodes.Expression:
        return self.binary_left(self.equality, TokenType.AND)

    def equality(self) -> nodes.Expression:
        return self.binary_left(self.comparison, TokenType.EQUAL_EQUAL, TokenType.BANG_EQUAL)

    def comparison(self) -> nodes.Expression:
        return self.binary_left(
            self.term,
            TokenType.LESS,
            TokenType.LESS_EQUAL,
            TokenType.GREATER,
            TokenType.GREATER_EQUAL,
        )

    def term(self) -> nodes.Expression:
        return self.binary_left(self.factor, TokenType.PLUS, TokenType.MINUS)

    def factor(self) -> nodes.Expression:
        return self.binary_left(self.unary, TokenType.STAR, TokenType.SLASH, TokenType.PERCENT)

    def unary(self) -> nodes.Expression:
        if self.match(TokenType.NOT, TokenType.MINUS):
            return nodes.UnaryExpression(self.previous(), self.unary())
        return self.call()

    def call(self) -> nodes.Expression:
        expression = self.primary()

        while self.match(TokenType.LEFT_PAREN):
            arguments: list[nodes.Expression] = []
            if not self.check(TokenType.RIGHT_PAREN):
                arguments.append(self.expression())
                while self.match(TokenType.COMMA):
                    arguments.append(self.expression())
            self.consume(TokenType.RIGHT_PAREN, "expected ')' after arguments")
            expression = nodes.CallExpression(expression, arguments)

        return expression

    def primary(self) -> nodes.Expression:
        if self.match(TokenType.NUMBER):
            return nodes.NumberLiteral(self.previous().literal)
        if self.match(TokenType.STRING):
            return nodes.StringLiteral(self.previous().literal)
        if self.match(TokenType.TRUE):
            return nodes.BooleanLiteral(True)
        if self.match(TokenType.FALSE):
            return nodes.BooleanLiteral(False)
        if self.match(TokenType.IDENTIFIER):
            return nodes.Identifier(self.previous().lexeme)
        if self.match(TokenType.LEFT_PAREN):
            expression = self.expression()
            self.consume(TokenType.RIGHT_PAREN, "expected ')' after expression")
            return expression
        raise ParserError(self.peek(), "expected expression")

    def binary_left(self, parse_operand, *token_types: TokenType) -> nodes.Expression:
        expression = parse_operand()

        while self.match(*token_types):
            operator = self.previous()
            right = parse_operand()
            expression = nodes.BinaryExpression(expression, operator, right)

        return expression

    def match(self, *token_types: TokenType) -> bool:
        for token_type in token_types:
            if self.check(token_type):
                self.advance()
                return True
        return False

    def consume(self, token_type: TokenType, message: str) -> Token:
        if self.check(token_type):
            return self.advance()
        raise ParserError(self.peek(), message)

    def check(self, token_type: TokenType) -> bool:
        if self.is_at_end():
            return token_type == TokenType.EOF
        return self.peek().type == token_type

    def check_next(self, token_type: TokenType) -> bool:
        next_index = self.current + 1
        if next_index >= len(self.tokens):
            return token_type == TokenType.EOF
        return self.tokens[next_index].type == token_type

    def advance(self) -> Token:
        if not self.is_at_end():
            self.current += 1
        return self.previous()

    def is_at_end(self) -> bool:
        return self.peek().type == TokenType.EOF

    def peek(self) -> Token:
        return self.tokens[self.current]

    def previous(self) -> Token:
        return self.tokens[self.current - 1]


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv

    if len(args) != 1:
        print("usage: python -m compiler.parser.parser <source.nv>", file=sys.stderr)
        return 2

    source_path = Path(args[0])

    try:
        source = source_path.read_text()
        tokens = Lexer(source).scan_tokens()
        program = Parser(tokens).parse()
    except OSError as exc:
        print(exc, file=sys.stderr)
        return 1
    except (LexerError, ParserError) as exc:
        print(f"{source_path}:{exc}", file=sys.stderr)
        return 1

    print(print_ast(program))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
