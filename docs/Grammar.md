# Nova Grammar v0.1 Alpha

This document defines the parser-facing grammar for Nova v0.1.

The grammar is written in EBNF-style notation. It describes valid token sequences after lexing, including indentation tokens emitted by the lexer.

## 1. Notation

```text
rule        ::= expression
optional    ::= [ expression ]
repetition  ::= { expression }
choice      ::= expression | expression
terminal    ::= "literal"
token       ::= TOKEN_NAME
```

`NEWLINE`, `INDENT`, `DEDENT`, and `EOF` are emitted by the lexer.

## 2. Program

```ebnf
program         ::= { statement NEWLINE* } EOF ;
```

## 3. Statements

```ebnf
statement       ::= import_statement
                  | function_statement
                  | if_statement
                  | repeat_statement
                  | return_statement
                  | say_statement
                  | assignment_statement
                  | expression_statement ;

import_statement
                ::= "go" import_target ;

import_target   ::= IDENTIFIER | STRING ;

function_statement
                ::= "fn" IDENTIFIER "(" [ parameter_list ] ")" block ;

parameter_list  ::= IDENTIFIER { "," IDENTIFIER } ;

if_statement    ::= "if" expression block { "orelse" expression block } [ "else" block ] ;

repeat_statement
                ::= "repeat" expression block ;

return_statement
                ::= "return" [ expression ] ;

say_statement   ::= "say" expression ;

assignment_statement
                ::= IDENTIFIER "=" expression ;

expression_statement
                ::= expression ;

block           ::= NEWLINE INDENT { statement NEWLINE* } DEDENT ;
```

Parser note: because `block` consumes the trailing `DEDENT`, an `orelse` or `else` token may legally appear immediately after the previous branch indentation returns to the parent level.

## 4. Expressions

Operators are listed from lowest precedence to highest precedence.

```ebnf
expression      ::= logical_or ;

logical_or      ::= logical_and { "or" logical_and } ;

logical_and     ::= equality { "and" equality } ;

equality        ::= comparison { ( "==" | "!=" ) comparison } ;

comparison      ::= term { ( "<" | "<=" | ">" | ">=" ) term } ;

term            ::= factor { ( "+" | "-" ) factor } ;

factor          ::= unary { ( "*" | "/" | "%" ) unary } ;

unary           ::= ( "not" | "-" ) unary
                  | call ;

call            ::= primary { "(" [ argument_list ] ")" } ;

argument_list   ::= expression { "," expression } ;

primary         ::= NUMBER
                  | STRING
                  | "true"
                  | "false"
                  | IDENTIFIER
                  | "(" expression ")" ;
```

## 5. Indentation Rules

Nova blocks are indentation-based.

The lexer is responsible for converting indentation changes into `INDENT` and `DEDENT` tokens.

Rules:

- A block starts after a statement header followed by `NEWLINE`.
- The next non-empty line must be indented more than the header line.
- Returning to a previous indentation level emits one or more `DEDENT` tokens.
- Indentation must match a previous indentation level when dedenting.
- Blank lines and comment-only lines do not affect indentation.
- Tabs are not allowed for indentation in v0.1.
- One indentation level is recommended as four spaces.

## 6. Ambiguity Rules

Assignment is a statement, not an expression.

```nova
age = 20
```

This is valid.

```nova
say age = 20
```

This is invalid.

Function calls are expressions.

```nova
result = add(1, 2)
say greet("Nova")
```

## 7. Parser Output

The parser should produce an AST rooted at `ProgramNode`.

Expected node families:

- `ProgramNode`
- `ImportNode`
- `AssignmentNode`
- `PrintNode`
- `IfNode`
- `OrelseBranch`
- `RepeatNode`
- `FunctionNode`
- `ReturnNode`
- `ExpressionStatementNode`
- `CallExpression`
- `BinaryExpression`
- `UnaryExpression`
- `Identifier`
- `NumberLiteral`
- `StringLiteral`
- `BooleanLiteral`

## 8. Example Parse Shape

Source:

```nova
say "Hello"
```

AST:

```text
ProgramNode
`-- PrintNode
    `-- StringLiteral("Hello")
```

Source:

```nova
if age >= 18
    say "Adult"
orelse age >= 13
    say "Teen"
else
    say "Child"
```

AST:

```text
ProgramNode
`-- IfNode
    |-- condition: BinaryExpression(">=")
    |   |-- Identifier("age")
    |   `-- NumberLiteral(18)
    |-- then_body
    |   `-- PrintNode
    |       `-- StringLiteral("Adult")
    |-- orelse_branches
    |   `-- OrelseBranch
    |       |-- condition: BinaryExpression(">=")
    |       |   |-- Identifier("age")
    |       |   `-- NumberLiteral(13)
    |       `-- body
    |           `-- PrintNode
    |               `-- StringLiteral("Teen")
    `-- else_body
        `-- PrintNode
            `-- StringLiteral("Child")
```
